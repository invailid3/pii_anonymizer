"""Тесты конфигурации."""

from pii.config import DEFAULT_SEED, Config, LoggingConfig, load_config


def test_default_config():
    cfg = load_config()
    assert isinstance(cfg, Config)
    assert cfg.seed == DEFAULT_SEED == 42
    assert cfg.logging.level == "INFO"
    assert isinstance(cfg.logging, LoggingConfig)


def test_load_config_from_yaml(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text(
        "seed: 7\nlogging:\n  level: DEBUG\n",
        encoding="utf-8",
    )
    cfg = load_config(path)
    assert cfg.seed == 7
    assert cfg.logging.level == "DEBUG"


def test_load_config_missing_file():
    try:
        load_config("does/not/exist.yaml")
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("Ожидался FileNotFoundError")


def test_from_mapping_rejects_non_dict():
    cfg = Config.from_mapping("not-a-dict")
    assert cfg.seed == DEFAULT_SEED
    assert cfg.logging.level == "INFO"
