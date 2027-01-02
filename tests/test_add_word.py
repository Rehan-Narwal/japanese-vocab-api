def test_adding_same_kana_only_word_twice_is_rejected(client, auth_headers, fake_jisho):
    first = client.post("/add", params={"word": "sayonara"}, headers=auth_headers)
    assert first.status_code == 200

    second = client.post("/add", params={"word": "sayonara"}, headers=auth_headers)
    assert second.status_code == 409

    words = client.get("/learning", headers=auth_headers).json()
    assert len(words) == 1

def test_different_kana_only_words_are_both_accepted(client, auth_headers, fake_jisho):
    client.post("/add", params={"word": "sayonara"}, headers=auth_headers)
    second = client.post("/add", params={"word": "arigatou"}, headers=auth_headers)
    assert second.status_code == 200

    words = client.get("/learning", headers=auth_headers).json()
    assert len(words) == 2


def test_adding_same_kanji_word_twice_is_rejected(client, auth_headers, fake_jisho):
    first = client.post("/add", params={"word": "suru"}, headers=auth_headers)
    assert first.status_code == 200

    second = client.post("/add", params={"word": "suru"}, headers=auth_headers)
    assert second.status_code == 409