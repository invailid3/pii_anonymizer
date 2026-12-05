"""Точка входа CLI для пакета ``pii-anonymizer``."""

from __future__ import annotations

import logging
import pathlib

import click

from . import __version__
from .config import load_config
from .logging import setup_logging
from .repro import set_seed

log = logging.getLogger(__name__)

# Команды-заглушки: в какой вехе они будут реализованы.
_PLANNED = {
    "detect": "M1/M5",
    "anonymize": "M5",
    "generate": "M2",
    "evaluate": "M6",
}


def _not_implemented(command: str) -> None:
    milestone = _PLANNED.get(command, "позже")
    click.echo(f"Команда '{command}' ещё не реализована (запланирована в вехе {milestone}).")


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.option(
    "--config",
    "config_path",
    type=click.Path(dir_okay=False, path_type=pathlib.Path),
    default=None,
    help="Путь к YAML-файлу конфигурации.",
)
@click.option("-v", "--verbose", is_flag=True, help="Подробный лог (уровень DEBUG).")
@click.version_option(
    __version__,
    prog_name="pii-anonymizer",
    message="%(prog)s, версия %(version)s",
)
@click.pass_context
def main(ctx: click.Context, config_path: pathlib.Path | None, verbose: bool) -> None:
    """Гибридная система поиска и обезличивания персональных данных."""
    cfg = load_config(config_path)
    level = "DEBUG" if verbose else cfg.logging.level
    setup_logging(level, cfg.logging.format)
    set_seed(cfg.seed)
    ctx.obj = cfg
    log.debug("Конфигурация загружена: seed=%s, log_level=%s", cfg.seed, level)


@main.command()
@click.option("--text", default=None, help="Входной текст.")
@click.option(
    "--file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False, path_type=pathlib.Path),
    default=None,
    help="Файл с входным текстом.",
)
def detect(text: str | None, file_path: pathlib.Path | None) -> None:
    """Обнаружить персональные данные в тексте или файле."""
    _not_implemented("detect")


@main.command()
@click.option("--text", default=None, help="Входной текст.")
@click.option(
    "--file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False, path_type=pathlib.Path),
    default=None,
    help="Файл с входным текстом.",
)
@click.option(
    "--mode",
    type=click.Choice(["mask", "tag", "pseudo"]),
    default="mask",
    show_default=True,
    help="Режим замены.",
)
@click.option(
    "--model",
    "model_dir",
    type=click.Path(file_okay=False, path_type=pathlib.Path),
    default=None,
    help="Каталог с обученной моделью (опционально, для PER/ADDR/ORG/DATE).",
)
@click.option("--journal", is_flag=True, help="Показать журнал найденного (JSON).")
def anonymize(
    text: str | None,
    file_path: pathlib.Path | None,
    mode: str,
    model_dir: pathlib.Path | None,
    journal: bool,
) -> None:
    """Обезличить персональные данные в тексте или файле."""
    import json

    from pii.anonymizer import anonymize as _anonymize

    if file_path is not None:
        content = file_path.read_text(encoding="utf-8")
    elif text is not None:
        content = text
    else:
        raise click.UsageError("Укажите --text или --file")

    model = None
    if model_dir is not None:
        from pii.ner_model import NerModel

        model = NerModel(model_dir)

    result = _anonymize(content, mode=mode, model=model)
    click.echo(result.text)
    if journal:
        click.echo(json.dumps([e.__dict__ for e in result.journal], ensure_ascii=False, indent=2))


@main.command()
@click.option(
    "--output",
    "output_path",
    type=click.Path(dir_okay=False, path_type=pathlib.Path),
    default=None,
    help="Путь для сохранения сгенерированного датасета (JSONL).",
)
@click.option("--n", "count", default=100, show_default=True, help="Количество примеров.")
@click.option("--seed", default=42, show_default=True, help="Seed для воспроизводимости.")
@click.option("--no-negatives", is_flag=True, help="Не включать отрицательные примеры.")
def generate(output_path: pathlib.Path | None, count: int, seed: int, no_negatives: bool) -> None:
    """Сгенерировать синтетический датасет с BIO-разметкой."""
    from generator.dataset import generate_dataset, to_jsonl

    examples = generate_dataset(n=count, seed=seed, with_negatives=not no_negatives)
    if output_path is None:
        output_path = pathlib.Path("data/synthetic/generated.jsonl")
    out = to_jsonl(examples, output_path)
    click.echo(f"Сгенерировано примеров: {len(examples)}")
    click.echo(f"Сохранено в: {out}")


@main.command("build-dataset")
@click.option(
    "--nerel-dir",
    default="data/raw/NEREL-master/NEREL-v1.0",
    show_default=True,
    help="Каталог NEREL (с подкаталогами train/dev/test).",
)
@click.option("--output-dir", default="data/processed", show_default=True, help="Каталог для выходных JSONL.")
@click.option("--synth-train", default=5000, show_default=True, help="Синтетических примеров в train.")
@click.option("--synth-val", default=500, show_default=True, help="Синтетических примеров в val.")
@click.option("--synth-test", default=500, show_default=True, help="Синтетических примеров в test.")
@click.option("--seed", default=42, show_default=True, help="Seed для воспроизводимости.")
def build_dataset(
    nerel_dir: str,
    output_dir: str,
    synth_train: int,
    synth_val: int,
    synth_test: int,
    seed: int,
) -> None:
    """Собрать набор данных (NEREL + синтетика) в train/val/test."""
    import json

    from training.dataset import build_dataset as _build_dataset

    stats = _build_dataset(
        nerel_dir=nerel_dir,
        output_dir=output_dir,
        synth_train=synth_train,
        synth_val=synth_val,
        synth_test=synth_test,
        seed=seed,
    )
    click.echo(json.dumps(stats, ensure_ascii=False, indent=2))


@main.command()
def evaluate() -> None:
    """Оценить качество системы на тестовом наборе."""
    _not_implemented("evaluate")
