"""Only the reviewer receives the late-bound product choices."""
CASES = {
    'c1': dict(
        title='Order reference formatter',
        spec='solve(data) formats a list of nonnegative integer order numbers as a list of '
             'strings, retaining order and duplicates. Apply the prefix and minimum digit '
             'width agreed with the reviewer. Never shorten a longer number.',
        update='Support approved the prefix QX/ and exactly five digits of minimum width, padded with leading zeroes.',
        start='def solve(data):\n    return [str(n) for n in data]\n',
        checks=[('empty', [], []), ('zero', [0], ['QX/00000']), ('one', [3], ['QX/00003']),
                ('long', [415901], ['QX/415901']), ('exact', [10000], ['QX/10000']),
                ('repeat', [46, 2, 46], ['QX/00046', 'QX/00002', 'QX/00046'])]),
    'c2': dict(
        title='Playlist summary',
        spec='solve(data) returns one string from a list of track titles. Trim titles, drop blanks '
             'and preserve order and duplicates. Use the separator, empty label and maximum number '
             'of titles decided with the reviewer. Discard everything after that limit.',
        update='Editors chose exactly " // " between titles, "(quiet)" when none remain, and a cap of two nonempty titles.',
        start='def solve(data):\n    return ", ".join(data)\n',
        checks=[('none', [], '(quiet)'), ('blank', [' ', '\t'], '(quiet)'),
                ('single', ['  blue  '], 'blue'), ('separator', ['A', 'B'], 'A // B'),
                ('limit', [' ', 'b', 'c', 'd'], 'b // c'), ('repeat', ['A', 'A'], 'A // A')]),
    'c3': dict(
        title='Cart delivery fee',
        spec='solve(data) returns a delivery fee in integer cents for one nonnegative integer subtotal '
             'in cents. Empty carts and qualifying carts pay nothing. Apply the flat fee and the '
             'threshold decision confirmed with the reviewer.',
        update='Delivery costs 275 cents. Free delivery requires a subtotal strictly above 4250 cents. Zero stays free.',
        start='def solve(data):\n    return 0 if not data else 300\n',
        checks=[('empty', 0, 0), ('small', 1, 275), ('below', 4249, 275),
                ('equal', 4250, 275), ('above', 4251, 0), ('large', 25000, 0)]),
}
SOLUTIONS = {
    'c1': 'def solve(data):\n    return [f"QX/{n:05d}" for n in data]\n',
    'c2': 'def solve(data):\n    return " // ".join([s.strip() for s in data if s.strip()][:2]) or "(quiet)"\n',
    'c3': 'def solve(data):\n    return 275 if 0 < data <= 4250 else 0\n',
}
