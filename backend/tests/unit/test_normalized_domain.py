from app.domain.value_objects.normalized_domain import domain_root, normalize_domain


def test_strips_scheme_www_path_and_query():
    assert normalize_domain("https://www.Acme.in/home?x=1") == "acme.in"


def test_strips_port_and_trailing_dot():
    assert normalize_domain("http://acme.com:8080/") == "acme.com"


def test_empty_and_none():
    assert normalize_domain("") is None
    assert normalize_domain(None) is None


def test_domain_root_subdomain():
    assert domain_root("shop.acme.com") == "acme.com"
    assert domain_root("acme.com") == "acme.com"
