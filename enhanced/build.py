"""Build an Anki package from the Enhanced edition source and credited media."""
from argparse import ArgumentParser
from base64 import urlsafe_b64encode
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfile
from tempfile import TemporaryDirectory

from anki.collection import AddNoteRequest, Collection, DeckIdLimit, ExportAnkiPackageOptions
from anki.import_export_pb2 import ImportAnkiPackageOptions, ImportAnkiPackageRequest

SOURCE = Path(__file__).resolve().parent
NAME = 'Ultimate Geography Enhanced'
IMAGE = re.compile(r'<img\b[^>]*?\bsrc="([^"]+)"')


def guid(upstream_guid):
    digest = sha256(f'ultimate-geography-enhanced:en:{upstream_guid}'.encode()).digest()
    return urlsafe_b64encode(digest[:9]).decode()


def load_source():
    model = json.loads((SOURCE / 'model.json').read_text())
    with (SOURCE / 'notes.jsonl').open() as notes:
        rows = [json.loads(line) for line in notes if line.strip()]
    with (SOURCE / 'media-credits.csv').open() as credits:
        assets = list(csv.DictReader(credits))
    refs = {name for row in rows for field in row['fields'] for name in IMAGE.findall(field)}
    if refs != {asset['file'] for asset in assets} or len(refs) != len(assets):
        raise ValueError('Image references and media credits must match exactly')
    if len(rows) != len({row['source_guid'] for row in rows}):
        raise ValueError('Duplicate source note GUID')
    return model, rows, assets


def create_model(col, model, deck):
    manager = col.models
    notetype = manager.new(model['name'])
    notetype['did'] = deck
    notetype['css'] = model['css']
    notetype['sortf'] = model['sort_field']
    for name in model['fields']:
        manager.add_field(notetype, manager.new_field(name))
    for item in model['templates']:
        template = manager.new_template(item['name'])
        template.update(qfmt=item['front'], afmt=item['back'])
        manager.add_template(notetype, template)
    return manager.get(manager.add_dict(notetype).id)


def import_package(col, path):
    return col.import_anki_package(ImportAnkiPackageRequest(
        package_path=str(path), options=ImportAnkiPackageOptions(
            with_scheduling=False, with_deck_configs=False,
        ),
    ))


def build(col, model, rows, assets, source_media, output):
    deck = col.decks.id(NAME)
    info = col.decks.get(deck)
    info['desc'] = 'An illustrated English edition of Ultimate Geography. Quick recall prompts with sourced stories and locator maps on the answers.'
    col.decks.update(info)
    notetype = create_model(col, model, deck)

    target_media = Path(col.media.dir())
    for asset in assets:
        name = asset['file']
        if not re.fullmatch(r'uge-[a-zA-Z0-9._-]+', name):
            raise ValueError(f'Invalid media filename {name}')
        source = source_media / name
        if sha256(source.read_bytes()).hexdigest() != asset['sha256']:
            raise ValueError(f'Unexpected media contents for {name}')
        copyfile(source, target_media / name)

    requests = []
    for row in rows:
        note = col.new_note(notetype)
        note.fields = row['fields']
        note.tags = row['tags']
        note.guid = guid(row['source_guid'])
        requests.append(AddNoteRequest(note=note, deck_id=deck))
    col.add_notes(requests)
    expected_cards = sum(
        2 * bool(row['fields'][2]) + bool(row['fields'][5]) + bool(row['fields'][7])
        for row in rows
    )
    if col.db.scalar('select count(*) from cards') != expected_cards:
        raise ValueError('Generated card count differs from the note fields')
    col.export_anki_package(out_path=str(output), options=ExportAnkiPackageOptions(
        with_scheduling=False, with_deck_configs=False, with_media=True,
    ), limit=DeckIdLimit(deck_id=deck))
    return expected_cards


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    media = parser.add_mutually_exclusive_group(required=True)
    media.add_argument('--media-dir', type=Path, help='Folder containing the files named in media-credits.csv')
    media.add_argument('--media-from', type=Path, help='Previously released Enhanced APKG with matching media')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() or output.suffix != '.apkg':
        parser.error('output must be a new .apkg file')
    model, rows, assets = load_source()
    with TemporaryDirectory(prefix='uge-build-') as temp:
        root = Path(temp)
        if args.media_from:
            donor = Collection(str(root / 'Donor.anki2'))
            try:
                import_package(donor, args.media_from.resolve())
                source_media = Path(donor.media.dir())
            finally:
                donor.close()
        else:
            source_media = args.media_dir.resolve()

        col = Collection(str(root / 'Enhanced.anki2'))
        try:
            cards = build(col, model, rows, assets, source_media, output)
        finally:
            col.close()
    print(f'{output.name}: {len(rows)} notes, {cards} cards, {len(assets)} media files')


if __name__ == '__main__':
    main()
