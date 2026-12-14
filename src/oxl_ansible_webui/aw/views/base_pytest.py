def test_sort_by_name():
    from aw.views.base import _sort_by_name

    assert _sort_by_name([(1, 'Zebra'), (2, 'apple'), (3, 'Banana')]) == \
        [(2, 'apple'), (3, 'Banana'), (1, 'Zebra')]
    assert _sort_by_name([]) == []
