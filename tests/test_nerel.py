"""Тесты конвертации NEREL."""

from pii.span import Span

from training.nerel import convert_nerel_document, flatten_spans, parse_nerel_ann


def test_parse_nerel_ann():
    ann = (
        "T1\tPERSON 0 11\tБарак Обама\n"
        "T2\tCITY 18 28\tВашингтоне\n"
        "R1\tKNOWS Arg1:T1 Arg2:T2\n"
        "N3\tReference T1 Wikidata:Q106481\n"
    )
    entities = parse_nerel_ann(ann)
    assert entities == [
        ("PERSON", 0, 11, "Барак Обама"),
        ("CITY", 18, 28, "Вашингтоне"),
    ]


def test_convert_maps_and_drops():
    txt = "Президент США Барак Обама родился в 1961 году."
    person, country, date, prof = "Барак Обама", "США", "1961 году", "Президент"
    ann = (
        f"T1\tPERSON {txt.index(person)} {txt.index(person) + len(person)}\t{person}\n"
        f"T2\tCOUNTRY {txt.index(country)} {txt.index(country) + len(country)}\t{country}\n"
        f"T3\tDATE {txt.index(date)} {txt.index(date) + len(date)}\t{date}\n"
        f"T4\tPROFESSION {txt.index(prof)} {txt.index(prof) + len(prof)}\t{prof}\n"
    )
    doc = convert_nerel_document(txt, ann, "d1")
    types = {s["type"] for s in doc["spans"]}
    assert types == {"PER", "ADDR", "DATE"}


def test_convert_bio_labels():
    txt = "Барак Обама жил в Вашингтоне."
    person, city = "Барак Обама", "Вашингтоне"
    ann = (
        f"T1\tPERSON {txt.index(person)} {txt.index(person) + len(person)}\t{person}\n"
        f"T2\tCITY {txt.index(city)} {txt.index(city) + len(city)}\t{city}\n"
    )
    doc = convert_nerel_document(txt, ann, "d2")
    assert doc["tokens"] == ["Барак", "Обама", "жил", "в", "Вашингтоне."]
    assert doc["ner_tags"] == ["B-PER", "I-PER", "O", "O", "B-ADDR"]


def test_flatten_nested():
    outer = Span("ADDR", 0, 12, 1.0, "gold", "столицы США")
    inner = Span("ADDR", 8, 11, 1.0, "gold", "США")
    flat = flatten_spans([outer, inner])
    assert len(flat) == 1
    assert flat[0].start == 0 and flat[0].end == 12
