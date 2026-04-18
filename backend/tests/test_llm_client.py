from app.llm.client import get_llm


def test_get_llm_returns_chat_openai():
    llm = get_llm()
    assert llm.model_name == "qwen-max"
    assert "dashscope.aliyuncs.com" in str(llm.openai_api_base)
