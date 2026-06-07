"""
微信公众号草稿箱上传工具
功能：上传图片到素材库 → 创建草稿（含封面图 + 正文HTML）
"""
import os
import sys
import io
import json
import time
import hashlib
import requests

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

APPID = os.environ.get("WECHAT_APPID", "")
SECRET = os.environ.get("WECHAT_APPSECRET", "")
API_BASE = "https://api.weixin.qq.com"

if not APPID or not SECRET:
    print("[ERROR] 请设置环境变量 WECHAT_APPID 和 WECHAT_APPSECRET")
    sys.exit(1)

# 缓存 token（有效期 7200 秒）
_token_cache = {"token": None, "expires_at": 0}

def get_access_token():
    """获取 access_token，带缓存"""
    now = time.time()
    if _token_cache["token"] and now < _token_cache["expires_at"]:
        return _token_cache["token"]

    print("[INFO] 获取 access_token...")
    resp = requests.get(
        f"{API_BASE}/cgi-bin/token",
        params={"grant_type": "client_credential", "appid": APPID, "secret": SECRET},
        timeout=15,
    )
    data = resp.json()
    if "access_token" not in data:
        raise Exception(f"获取 token 失败: {data}")

    _token_cache["token"] = data["access_token"]
    _token_cache["expires_at"] = now + data["expires_in"] - 300  # 提前5分钟过期
    print("[OK] access_token 获取成功")
    return data["access_token"]

def upload_image(token, filepath):
    """上传图片到永久素材库，返回 media_id"""
    filename = os.path.basename(filepath)
    print(f"[INFO] 上传图片: {filename}")

    url = f"{API_BASE}/cgi-bin/material/add_material?access_token={token}&type=image"
    with open(filepath, "rb") as f:
        files = {"media": (filename, f, "image/png")}
        resp = requests.post(url, files=files, timeout=60)

    data = resp.json()
    if "media_id" not in data:
        raise Exception(f"上传失败 {filename}: {data}")

    media_id = data["media_id"]
    url_out = data.get("url", "")
    print(f"[OK] {filename} → media_id: {media_id}")
    return media_id, url_out

def upload_content_image(token, filepath):
    """上传图片到正文素材（用于文章正文中的图片），返回 URL"""
    filename = os.path.basename(filepath)
    print(f"[INFO] 上传正文图片: {filename}")

    url = f"{API_BASE}/cgi-bin/media/uploadimg?access_token={token}"
    with open(filepath, "rb") as f:
        files = {"media": (filename, f, "image/png")}
        resp = requests.post(url, files=files, timeout=60)

    data = resp.json()
    if "url" not in data:
        raise Exception(f"上传正文图片失败 {filename}: {data}")

    img_url = data["url"]
    print(f"[OK] {filename} → {img_url[:80]}...")
    return img_url

def create_draft(token, title, content_html, thumb_media_id, digest="", author="AI混子-俊"):
    """创建草稿"""
    print(f"[INFO] 创建草稿: {title}")

    url = f"{API_BASE}/cgi-bin/draft/add?access_token={token}"
    payload = {
        "articles": [
            {
                "title": title,
                "author": author,
                "digest": digest,
                "content": content_html,
                "thumb_media_id": thumb_media_id,
                "need_open_comment": 0,
                "only_fans_can_comment": 0,
            }
        ]
    }
    # 确保 UTF-8 编码
    resp = requests.post(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        timeout=30,
    )
    data = resp.json()

    if "media_id" not in data:
        raise Exception(f"创建草稿失败: {data}")

    print(f"[OK] 草稿创建成功! media_id: {data['media_id']}")
    print(f"[OK] 请到公众号后台 → 草稿箱 中查看")
    return data["media_id"]

def process_html_images(html_path, images_dir, token):
    """读取 HTML，找到所有 ./images/ 引用，上传替换为微信 URL"""
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    import re
    # 匹配 src="./images/xxx.png" 或 src="./images/xxx.jpg"
    pattern = r'src="\./images/([^"]+)"'
    matches = re.findall(pattern, html)

    if not matches:
        print("[INFO] HTML 中没有找到本地图片引用")
        return html

    print(f"[INFO] 发现 {len(matches)} 张本地图片，开始上传...")

    for filename in matches:
        filepath = os.path.join(images_dir, filename)
        if not os.path.exists(filepath):
            print(f"[WARN] 图片不存在: {filepath}，跳过")
            continue

        # 上传到微信正文素材
        wx_url = upload_content_image(token, filepath)
        # 替换 HTML 中的路径
        old_src = f'./images/{filename}'
        html = html.replace(old_src, wx_url)
        print(f"  替换: {old_src} → {wx_url[:80]}...")

    return html

def main():
    # ========== 配置区（使用前请修改） ==========
    # 文章标题
    article_title = "示例文章标题"
    # 文章摘要
    article_digest = "示例文章摘要"
    # HTML 文件路径
    html_path = r"output\example.html"
    # 图片目录
    images_dir = r"output\images"
    # 封面图（用作草稿封面）
    cover_image = os.path.join(images_dir, "01_cover.png")
    # ============================

    print("=" * 60)
    print("微信公众号草稿箱上传工具")
    print("=" * 60)

    # Step 1: 获取 token
    token = get_access_token()

    # Step 2: 上传封面图到永久素材库（获取 thumb_media_id）
    if os.path.exists(cover_image):
        thumb_media_id, _ = upload_image(token, cover_image)
    else:
        raise Exception(f"封面图不存在: {cover_image}")

    # Step 3: 处理 HTML，上传正文图片并替换路径
    content_html = process_html_images(html_path, images_dir, token)

    # Step 4: 提取正文区域（用注释标记定位，不用正则嵌套 section）
    import re
    start_marker = "<!-- ========== 正文开始 ========== -->"
    end_marker = "<!-- ========== 正文结束 ========== -->"
    start_idx = content_html.find(start_marker)
    end_idx = content_html.find(end_marker)

    if start_idx != -1 and end_idx != -1:
        # 取两个标记之间的内容（去掉标记本身）
        content_html = content_html[start_idx + len(start_marker):end_idx].strip()
        print("[OK] 已提取正文区域（按注释标记）")
    else:
        print("[WARN] 未找到正文标记，尝试提取 section data-role=outer")
        match = re.search(r'<section data-role="outer"', content_html)
        if match:
            content_html = content_html[match.start():]
            # 去掉尾部预览代码
            end_tags = ["</div>", "</body>", "</html>"]
            for tag in end_tags:
                idx = content_html.find(tag)
                if idx != -1:
                    content_html = content_html[:idx]
            content_html = content_html.strip()
            print("[OK] 已提取 section data-role=outer 到结尾")
        else:
            print("[WARN] 无法定位正文，使用完整 HTML")

    # Step 5: 创建草稿
    create_draft(
        token=token,
        title=article_title,
        content_html=content_html,
        thumb_media_id=thumb_media_id,
        digest=article_digest,
    )

    print("\n" + "=" * 60)
    print("[DONE] 全部完成！到公众号后台草稿箱查看编辑。")
    print("=" * 60)

if __name__ == "__main__":
    main()
