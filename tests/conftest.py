import pytest


@pytest.fixture(autouse=True)
def _isolate_env(monkeypatch, tmp_path_factory):
    """Tests never read the developer's real instance, keys or data home."""
    for var in ("FACTPACK_INSTANCE", "FACTPACK_CONFIG_DIR", "FACTPACK_ARCHIVE_REPO", "FACTPACK_VAULT", "FACTPACK_USE_OPENCLAW",
                "FACTPACK_GITHUB_TOKEN", "GITHUB_TOKEN", "FACTPACK_DISCORD_WEBHOOK_URL", "FACTPACK_TELEGRAM_BOT_TOKEN",
                "FACTPACK_TELEGRAM_CHAT_ID", "FACTPACK_DELIVERY", "FACTPACK_FEISHU_WEBHOOK_URL", "FACTPACK_FEISHU_SECRET",
                "FACTPACK_WECOM_WEBHOOK_URL", "FACTPACK_DINGTALK_WEBHOOK_URL", "FACTPACK_DINGTALK_SECRET",
                "FACTPACK_LANGUAGE", "FACTPACK_TIMEZONE", "FACTPACK_RSSHUB_URL", "FACTPACK_SECTIONS",
                "FACTPACK_LLM_PROVIDER", "FACTPACK_OLLAMA_BASE_URL", "GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY",
                "ANTHROPIC_BASE_URL", "DEEPSEEK_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("FACTPACK_HOME", str(tmp_path_factory.mktemp("home")))
