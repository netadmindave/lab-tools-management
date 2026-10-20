def test_external_reference_survives_a_preset(bench):
    sa = bench.sa
    sa.write_option("ext_ref", True)
    assert sa.ext_ref() is True
    sa.write_option("preset")                    # IP sets FREF INT on the real instrument
    assert sa.ext_ref() is True                  # re-applied
    sa.fref_keep = False
    sa.write_option("preset")
    assert sa.ext_ref() is False


def test_reference_is_on_the_references_panel(all_addons):
    from labtools.addonkit import REGISTRY
    assert {r.role: r.mode for r in REGISTRY.references}.get("sa") == "switch"
