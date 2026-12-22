import pytest
from providers.mock import generate


@pytest.mark.parametrize(
    "request_options",
    [
        {"provider": "openai"},
        {"cost": 0.01},
        {"cost": -1},
        {"action": "upload"},
        {"action": "publish"},
        {"action": "schedule"},
    ],
)
def test_denied_before_io(tmp_path, request_options):
    with pytest.raises(PermissionError):
        generate("image", tmp_path, **request_options)
    assert not list(tmp_path.iterdir())


def test_mock_outputs(tmp_path):
    assert generate("story", tmp_path)
    for kind in ("image", "video", "speech"):
        assert generate(kind, tmp_path).stat().st_size > 44
