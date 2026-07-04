from app.infrastructure.integrations.websearch.contact_extractor import extract_contacts


def test_extracts_named_email():
    text = "Reach our head of sales at jane.doe@acme.com for a demo."
    contacts = extract_contacts(text)
    assert len(contacts) == 1
    assert contacts[0].email == "jane.doe@acme.com"
    assert contacts[0].name == "jane.doe"
    assert contacts[0].is_reachable


def test_generic_mailbox_gets_generic_label():
    text = "Contact us at info@acme.com or support@acme.com."
    contacts = extract_contacts(text)
    assert all(c.name == "General Contact" for c in contacts)
    assert {c.email for c in contacts} == {"info@acme.com", "support@acme.com"}


def test_falls_back_to_phone_when_no_email():
    text = "Call us on +1 415 555 0134 for enquiries."
    contacts = extract_contacts(text)
    assert len(contacts) == 1
    assert contacts[0].phone
    assert contacts[0].is_reachable


def test_no_contacts_found_returns_empty_list():
    assert extract_contacts("Welcome to our company. We build great software.") == []


def test_attaches_linkedin_url_when_present():
    text = "Email hello@acme.com or find us at https://www.linkedin.com/company/acme"
    contacts = extract_contacts(text)
    assert contacts[0].linkedin_url == "https://www.linkedin.com/company/acme"
