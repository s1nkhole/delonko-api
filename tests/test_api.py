PROJECT = {
    "name": "Тестовый проект",
    "fpg_grant_id": "ФПГ-2025-123456",
    "start_date": "2025-01-01",
    "end_date": "2025-12-31",
    "org_size": 5,
    "description": "Описание",
}

EVENT = {
    "title": "Семинар",
    "date": "2025-03-10",
    "location": "Москва",
    "description": "Описание мероприятия",
    "participants": [{"pseudonym": "P-0a1b2c3d", "category": "волонтёр"}],
    "attachments": [
        {"file_name": "list.pdf", "material_type": "список", "url": "https://example.org/list.pdf"}
    ],
}

INDICATOR = {
    "name": "Количество консультаций",
    "indicator_type": "количественный",
    "value": 5,
    "target_value": 10,
    "unit": "шт",
    "period": "месяц",
}


def create_project(client, **changes):
    body = dict(PROJECT)
    body.update(changes)
    return client.post("/api/v1/projects", json=body)


def create_event(client, project_id, **changes):
    body = dict(EVENT)
    body.update(changes)
    return client.post(f"/api/v1/projects/{project_id}/events", json=body)


def create_report(client, project_id):
    return client.post(
        "/api/v1/reports",
        json={"project_id": project_id, "period_start": "2025-03-01", "period_end": "2025-03-31"},
    )


# --- проекты ---

def test_create_project(client):
    response = create_project(client)
    assert response.status_code == 201
    data = response.json()
    assert data["id"].startswith("prj_")
    assert data["status"] == "активен"


def test_project_wrong_grant_format(client):
    assert create_project(client, fpg_grant_id="FPG-2025-1").status_code == 422
    assert create_project(client, fpg_grant_id="ФПГ-25-1").status_code == 422


def test_project_end_before_start(client):
    response = create_project(client, start_date="2025-05-01", end_date="2025-04-01")
    assert response.status_code == 422


def test_project_org_size_out_of_range(client):
    assert create_project(client, org_size=0).status_code == 422
    assert create_project(client, org_size=51).status_code == 422
    assert create_project(client, org_size=50).status_code == 201


def test_update_project_writes_history(client):
    project_id = create_project(client).json()["id"]

    response = client.put(
        f"/api/v1/projects/{project_id}",
        json={"name": "Новое название", "org_size": 7, "description": "Описание"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Новое название"

    history = client.get(f"/api/v1/projects/{project_id}/history").json()
    # description не менялось, поэтому в журнале только два изменения
    assert {h["field"] for h in history} == {"name", "org_size"}
    name_row = [h for h in history if h["field"] == "name"][0]
    assert name_row["old_value"] == "Тестовый проект"
    assert name_row["new_value"] == "Новое название"


def test_history_is_kept_after_next_update(client):
    project_id = create_project(client).json()["id"]
    client.put(f"/api/v1/projects/{project_id}", json={"org_size": 6})
    client.put(f"/api/v1/projects/{project_id}", json={"org_size": 8})
    history = client.get(f"/api/v1/projects/{project_id}/history").json()
    assert [h["new_value"] for h in history] == ["6", "8"]


def test_update_checks_dates_against_saved_values(client):
    project_id = create_project(client).json()["id"]
    response = client.put(f"/api/v1/projects/{project_id}", json={"end_date": "2024-01-01"})
    assert response.status_code == 422


def test_update_unknown_project(client):
    assert client.put("/api/v1/projects/prj_nope", json={"org_size": 3}).status_code == 404


# --- мероприятия ---

def test_create_event(client):
    project_id = create_project(client).json()["id"]
    response = create_event(client, project_id)
    assert response.status_code == 201
    assert response.json()["participant_count"] == 1


def test_event_unknown_project(client):
    assert create_event(client, "prj_nope").status_code == 404


def test_event_empty_title_or_date(client):
    project_id = create_project(client).json()["id"]
    assert create_event(client, project_id, title="").status_code == 422
    assert create_event(client, project_id, title="   ").status_code == 422
    assert create_event(client, project_id, date="").status_code == 422


def test_event_description_can_be_empty(client):
    project_id = create_project(client).json()["id"]
    assert create_event(client, project_id, description="").status_code == 201


def test_event_rejects_real_names(client):
    project_id = create_project(client).json()["id"]
    bad_pseudonym = [{"pseudonym": "Иванов Иван", "category": "волонтёр"}]
    assert create_event(client, project_id, participants=bad_pseudonym).status_code == 422

    extra_field = [{"pseudonym": "P-0a1b2c3d", "category": "волонтёр", "full_name": "Иванов Иван"}]
    assert create_event(client, project_id, participants=extra_field).status_code == 422


# --- показатели ---

def test_indicator_deviation_and_warning(client):
    project_id = create_project(client).json()["id"]
    event_id = create_event(client, project_id).json()["id"]

    response = client.post(
        f"/api/v1/projects/{project_id}/indicators", json=dict(INDICATOR, event_id=event_id)
    )
    assert response.status_code == 201
    data = response.json()
    assert data["deviation_pct"] == -50.0
    assert data["warning"] == "Фактическое значение ниже целевого более чем на 30%"


def test_indicator_without_warning(client):
    project_id = create_project(client).json()["id"]
    response = client.post(
        f"/api/v1/projects/{project_id}/indicators", json=dict(INDICATOR, value=9)
    )
    assert response.json()["deviation_pct"] == -10.0
    assert response.json()["warning"] is None


def test_indicator_zero_or_missing_target(client):
    project_id = create_project(client).json()["id"]
    for target in (0, None):
        response = client.post(
            f"/api/v1/projects/{project_id}/indicators", json=dict(INDICATOR, target_value=target)
        )
        assert response.status_code == 201
        assert response.json()["deviation_pct"] is None
        assert response.json()["warning"]


def test_qualitative_indicator_out_of_range(client):
    project_id = create_project(client).json()["id"]
    body = dict(INDICATOR, indicator_type="качественный", value=7, target_value=4, unit="балл")
    assert client.post(f"/api/v1/projects/{project_id}/indicators", json=body).status_code == 422
    body["value"] = 0
    assert client.post(f"/api/v1/projects/{project_id}/indicators", json=body).status_code == 422
    body["value"] = 5
    assert client.post(f"/api/v1/projects/{project_id}/indicators", json=body).status_code == 201


def test_indicator_event_from_other_project(client):
    first_id = create_project(client).json()["id"]
    second_id = create_project(client).json()["id"]
    event_id = create_event(client, first_id).json()["id"]

    response = client.post(
        f"/api/v1/projects/{second_id}/indicators", json=dict(INDICATOR, event_id=event_id)
    )
    assert response.status_code == 404


def test_indicator_unknown_project(client):
    assert client.post("/api/v1/projects/prj_nope/indicators", json=INDICATOR).status_code == 404


# --- отчёты ---

def make_full_project(client):
    project_id = create_project(client).json()["id"]
    event_id = create_event(client, project_id).json()["id"]
    client.post(
        f"/api/v1/projects/{project_id}/indicators", json=dict(INDICATOR, event_id=event_id)
    )
    return project_id


def test_report_and_submit(client):
    project_id = make_full_project(client)

    report = create_report(client, project_id)
    assert report.status_code == 201
    data = report.json()
    assert data["status"] == "черновик"
    assert data["completeness_pct"] == 100
    assert data["summary"]["indicators_total"] == 1
    assert data["summary"]["indicators_with_target"] == 1
    assert len(data["summary"]["warnings"]) == 1  # отклонение -50%

    submit = client.post(f"/api/v1/reports/{data['id']}/submit")
    assert submit.status_code == 200
    assert submit.json()["status"] == "утверждён"

    # второй раз нельзя
    assert client.post(f"/api/v1/reports/{data['id']}/submit").status_code == 409


def test_submit_incomplete_report(client):
    project_id = create_project(client).json()["id"]
    event_id = create_event(client, project_id, description="", attachments=[]).json()["id"]
    client.post(
        f"/api/v1/projects/{project_id}/indicators", json=dict(INDICATOR, event_id=event_id)
    )

    report = create_report(client, project_id).json()
    assert report["completeness_pct"] == 86
    assert client.post(f"/api/v1/reports/{report['id']}/submit").status_code == 400


def test_report_for_empty_period(client):
    project_id = make_full_project(client)
    response = client.post(
        "/api/v1/reports",
        json={"project_id": project_id, "period_start": "2024-01-01", "period_end": "2024-01-31"},
    )
    assert response.status_code == 201
    assert response.json()["completeness_pct"] == 0
    assert response.json()["summary"]["indicators_total"] == 0


def test_report_period_is_inclusive(client):
    project_id = create_project(client).json()["id"]
    event_id = create_event(client, project_id, date="2025-03-31").json()["id"]
    client.post(
        f"/api/v1/projects/{project_id}/indicators", json=dict(INDICATOR, event_id=event_id)
    )
    report = create_report(client, project_id).json()
    assert report["summary"]["indicators_total"] == 1


def test_report_wrong_period_and_project(client):
    project_id = create_project(client).json()["id"]
    wrong_period = client.post(
        "/api/v1/reports",
        json={"project_id": project_id, "period_start": "2025-04-01", "period_end": "2025-03-01"},
    )
    assert wrong_period.status_code == 422

    unknown = client.post(
        "/api/v1/reports",
        json={"project_id": "prj_nope", "period_start": "2025-03-01", "period_end": "2025-03-31"},
    )
    assert unknown.status_code == 404


def test_submit_unknown_report(client):
    assert client.post("/api/v1/reports/rep_nope/submit").status_code == 404
