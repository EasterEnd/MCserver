# ==================== 账号信息（运行前必填） ====================
# ⚠️ 安全警告：请立即去 GitHub 撤销你之前暴露的 Token，并在这里填入新生成的 Token！
GITHUB_TOKEN = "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"          
REPO_OWNER   = "EasterEnd"
REPO_NAME    = "MCserver"
BRANCH       = "main"      # 若仓库默认分支是 master，改成 "master"
LOCAL_FILE   = "server.zip"          # 当前路径下的文件名
REMOTE_PATH  = "server.zip"          # 上传到仓库里的路径（可改成 "res/server.zip"）
COMMIT_MSG   = "Upload server.zip"
# ================================================================

import base64
import os
import sys
import requests
import urllib3

# 关闭 SSL 验证会触发警告，这里禁用警告输出，保持控制台干净
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

API = "https://api.github.com"


def get_existing_sha(headers, remote_path):
    """若文件已存在，返回其 sha；不存在返回 None。"""
    url = f"{API}/repos/{REPO_OWNER}/{REPO_NAME}/contents/{remote_path}"
    # 增加 verify=False 跳过 SSL 证书验证
    r = requests.get(url, headers=headers,
                     params={"ref": BRANCH}, timeout=30, verify=False)
    if r.status_code == 200:
        return r.json()["sha"]
    if r.status_code == 404:
        return None
    raise RuntimeError(f"查询文件失败: {r.status_code} {r.text}")


def main():
    if not GITHUB_TOKEN or GITHUB_TOKEN == "你的新GitHub_Token":
        sys.exit("请先在脚本开头填写有效的 GITHUB_TOKEN")

    if not os.path.isfile(LOCAL_FILE):
        sys.exit(f"当前目录下找不到 {LOCAL_FILE}，请确认是在 server.zip 所在目录运行")

    size = os.path.getsize(LOCAL_FILE)
    if size > 100 * 1024 * 1024:
        sys.exit(f"文件 {size / 1024 / 1024:.1f} MB，超过 Contents API 的 100 MB 上限，"
                 "请改用 git 推送或 Git LFS")

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    with open(LOCAL_FILE, "rb") as f:
        content_b64 = base64.b64encode(f.read()).decode()

    sha = get_existing_sha(headers, REMOTE_PATH)

    payload = {
        "message": COMMIT_MSG,
        "content": content_b64,
        "branch": BRANCH,
    }
    if sha:
        payload["sha"] = sha   # 覆盖已有文件必须带 sha

    url = f"{API}/repos/{REPO_OWNER}/{REPO_NAME}/contents/{REMOTE_PATH}"
    # 增加 verify=False 跳过 SSL 证书验证
    r = requests.put(url, headers=headers, json=payload, timeout=120, verify=False)

    if r.status_code in (200, 201):
        print("上传成功：", r.json()["content"]["html_url"])
    else:
        print("上传失败：", r.status_code, r.text)
        sys.exit(1)


if __name__ == "__main__":
    main()
