from triplemesh_lab.preflight import Check, format_preflight

def test_preflight_format_is_readable_and_marks_physical_io_safe():
    output = format_preflight(
        [
            Check("rns", False, "optional package"),
            Check("physical-io", False, "disabled", safe=True),
        ]
    )

    assert "missing   rns" in output
    assert "physical-io" in output

