"""Server-side client for a published Alibaba Cloud Bailian workflow."""
import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

class BailianError(Exception):
    """A sanitized error safe to present to a demo visitor."""

def ask_workflow(app_id, api_key, prompt, session_id=None, timeout=90):
    """Return (answer, session_id) from DashScope's Beijing application API."""
    if not str(prompt).strip():
        raise BailianError("请输入问题。")
    input_data = {"prompt": prompt}
    if session_id:
        input_data["session_id"] = session_id
    body = json.dumps({"input": input_data, "parameters": {}, "debug": {}},
                      ensure_ascii=False).encode("utf-8")
    url = "https://dashscope.aliyuncs.com/api/v1/apps/" + quote(app_id, safe="") + "/completion"
    req = Request(url, data=body, method="POST", headers={
        "Authorization": "Bearer " + api_key,
        "Content-Type": "application/json"
    })
    try:
        with urlopen(req, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in (401, 403):
            message = "百炼鉴权失败，请管理员检查 API Key、应用权限和业务空间。"
        elif exc.code == 404:
            message = "未找到应用，请检查 APP ID、是否发布及地域。"
        elif exc.code == 429:
            message = "服务调用过于频繁或已达限制，请稍后再试。"
        else:
            message = f"百炼接口返回 HTTP {exc.code}，请稍后再试。"
        raise BailianError(message) from None
    except (URLError, TimeoutError, OSError):
        raise BailianError("暂时无法连接百炼服务，请稍后再试。") from None
    except (ValueError, UnicodeError):
        raise BailianError("接口返回格式异常。") from None
    output = data.get("output") if isinstance(data, dict) else None
    if not isinstance(output, dict):
        raise BailianError("接口未返回 output，请检查工作流配置。")
    answer = output.get("text")
    if not isinstance(answer, str) or not answer.strip():
        raise BailianError("工作流返回空回答。请管理员检查聚合节点和结束节点的输出。")
    new_session = output.get("session_id")
    return answer.strip(), (new_session if isinstance(new_session, str) and new_session else session_id)
