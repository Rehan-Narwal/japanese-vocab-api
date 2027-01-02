def test_adding_same_kana_only_word_twice_is_rejected(client, auth_headers, fake_jisho):
    first = client.post("/add", params={"word": "sayonara"}, headers=auth_headers)
    assert first.status_code == 200

    second = client.post("/add", params={"word": "sayonara"}, headers=auth_headers)
    assert second.status_code == 409

    words = client.get("/learning", headers=auth_headers).json()
    assert len(words) == 1