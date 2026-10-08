#!/usr/bin/env python3
"""
微信公众号一键发布（服务器中转版）
================================
解决家庭宽带动态 IP 导致微信白名单频繁失效的问题。
文章从云服务器（固定 IP）上传，白名单只加一次，永久生效。

用法（PowerShell）：
    $env:SERVER_HOST="你的服务器IP"
    $env:SERVER_USER="ubuntu"
    $env:SERVER_KEY="C:\Users\你\.ssh\id_rsa"
    python wechat_publish_server.py `
        --html   "D:\...\output\文章.html" `
        --images "D:\...\images" `
        --title  "文章标题" `
        --digest "文章摘要"

可选：
    --cover "00-封面.png"   封面图文件名（images 下，默认 00-封面.png）
    --norun                 只部署不跑（调试用）

自动流程：上传 HTML+图+脚本 → 改配置区 → 服务器跑 upload → 草稿箱
依赖：paramiko（本地）、服务器端 python3+requests（已就绪）
凭证：服务器 ~/.wechat_env（首次已配，不用再管）
"""
import paramiko, os, sys, io, argparse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

HOST = os.environ.get("SERVER_HOST", "")
USER = os.environ.get("SERVER_USER", "ubuntu")
KEY = os.environ.get("SERVER_KEY", os.path.expanduser("~/.ssh/id_rsa"))
REMOTE = os.environ.get("SERVER_REMOTE", "/home/ubuntu/wechat-upload")
SKILL_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "upload_to_wechat.py")


def main():
    ap = argparse.ArgumentParser(description="公众号一键发布(服务器中转)")
    ap.add_argument("--html", required=True, help="本地 HTML 文件路径")
    ap.add_argument("--images", required=True, help="本地 images 目录")
    ap.add_argument("--title", required=True, help="文章标题")
    ap.add_argument("--digest", required=True, help="文章摘要")
    ap.add_argument("--cover", default="00-封面.png", help="封面图文件名")
    ap.add_argument("--norun", action="store_true", help="只部署不跑")
    args = ap.parse_args()

    if not HOST:
        print("[ERROR] 请先设 SERVER_HOST 环境变量"); sys.exit(1)
    if not os.path.exists(KEY):
        print(f"[ERROR] SSH 私钥不存在: {KEY}（可用 SERVER_KEY 指定）"); sys.exit(1)
    if not os.path.exists(args.html):
        print(f"[ERROR] HTML 不存在: {args.html}"); sys.exit(1)
    if not os.path.isdir(args.images):
        print(f"[ERROR] images 目录不存在: {args.images}"); sys.exit(1)

    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(HOST, username=USER, key_filename=KEY, timeout=15)
    sftp = cli.open_sftp()
    print(f"[OK] 连接服务器 {HOST}")

    def run(cmd):
        _, o, e = cli.exec_command(cmd); o.channel.recv_exit_status()
        return o.read().decode().strip(), e.read().decode().strip()

    print("[1/3] 上传文件...")
    sftp.put(SKILL_SCRIPT, f"{REMOTE}/upload_to_wechat.py")
    sftp.put(args.html, f"{REMOTE}/article.html")
    try: sftp.mkdir(f"{REMOTE}/images")
    except: pass
    n = 0
    for fn in sorted(os.listdir(args.images)):
        if fn.lower().endswith(('.png', '.jpg', '.jpeg')):
            sftp.put(os.path.join(args.images, fn), f"{REMOTE}/images/{fn}"); n += 1
    print(f"    HTML + {n} 张图")

    print("[2/3] 改服务器脚本配置区...")
    def esc(s):  # 转义 sed 替换串里的特殊字符
        return s.replace("\\", "\\\\").replace("&", "\\&").replace("|", "\\|")
    t, d, c = esc(args.title), esc(args.digest), esc(args.cover)
    run(f"""sed -i 's|^    article_title = .*|    article_title = "{t}"|' {REMOTE}/upload_to_wechat.py""")
    run(f"""sed -i 's|^    article_digest = .*|    article_digest = "{d}"|' {REMOTE}/upload_to_wechat.py""")
    run(f"""sed -i 's|^    html_path = .*|    html_path = "{REMOTE}/article.html"|' {REMOTE}/upload_to_wechat.py""")
    run(f"""sed -i 's|^    images_dir = .*|    images_dir = "{REMOTE}/images"|' {REMOTE}/upload_to_wechat.py""")
    run(f"""sed -i 's|^    cover_image = .*|    cover_image = os.path.join(images_dir, "{c}")|' {REMOTE}/upload_to_wechat.py""")
    print("    OK")

    if args.norun:
        print("[3/3] --norun 模式，跳过执行"); sftp.close(); cli.close(); return

    print("[3/3] 在服务器跑 upload 脚本...\n")
    cmd = f"cd {REMOTE} && source ~/.wechat_env && python3 upload_to_wechat.py"
    _, o, e = cli.exec_command(cmd, timeout=300); o.channel.recv_exit_status()
    print(o.read().decode("utf-8", "replace"))
    err = e.read().decode("utf-8", "replace").strip()
    if err: print("[stderr]", err)
    sftp.close(); cli.close()


if __name__ == "__main__":
    main()
