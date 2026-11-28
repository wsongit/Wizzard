"""Read layered 64-pixel still-life compositions, in painter’s order."""


def study(specimen):
    objects = []
    for item in specimen.split(";"):
        name, x, y, scale, tone = item.split()
        objects.append((name, int(x), int(y), float(scale), tone))
    return objects


def folio(sheet):
    cards = [study(line) for line in sheet.strip().splitlines()]
    assert len(cards) == 6
    return cards
