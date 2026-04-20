import os
from unittest.mock import patch

from app.llm.client import get_llm


def test_get_llm_returns_chat_openai():
    # Unset proxy env vars that cause socksio import errors
    env_overrides = {k: "" for k in ("all_proxy", "ALL_PROXY", "http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY") if k in os.environ}
    with patch.dict(os.environ, env_overrides):
        llm = get_llm()
        assert llm.model_name == "qwen3-max-2026-01-23"
        assert "dashscope.aliyuncs.com" in str(llm.openai_api_base)
