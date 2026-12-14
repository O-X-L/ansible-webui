from types import SimpleNamespace


def _choice(id_, name):
    return SimpleNamespace(id=id_, name=name)


def test_obj_to_svelte_choices_sorted():
    from aw.api_endpoints.frontend import _obj_to_svelte_choices

    result = _obj_to_svelte_choices([
        _choice(1, 'Zebra'),
        _choice(2, 'apple'),
        _choice(3, 'Banana'),
    ])
    assert [(c['value'], c['name']) for c in result] == [(2, 'apple'), (3, 'Banana'), (1, 'Zebra')]


def test_obj_to_svelte_choices_empty():
    from aw.api_endpoints.frontend import _obj_to_svelte_choices

    assert _obj_to_svelte_choices([]) == []


def test_django_to_svelte_choices_keeps_order():
    from aw.api_endpoints.frontend import _django_to_svelte_choices

    result = _django_to_svelte_choices([(1, 'Second'), (2, 'First')])
    assert [(c['value'], c['name']) for c in result] == [(1, 'Second'), (2, 'First')]
