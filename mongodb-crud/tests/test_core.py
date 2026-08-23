import asyncio

import pytest

from mongodb_crud import MongoCRUD

AMURI = "mongodb+srv://Focus1:PjHN8M4P7bR1tuKS@cluster0.tvssqty.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
TEST_DB = "mongodb_crud_test"


@pytest.fixture
async def crud():
    c = await MongoCRUD.connect(AMURI, TEST_DB)
    yield c
    c.client.drop_database(TEST_DB)
    c.close()


@pytest.mark.asyncio
async def test_insert_and_find_scope(crud):
    cid = await crud.insert_one(
        "subscribers", {"email": "a@b.co"}, workspace_id="tenant1", user_id="u1"
    )
    assert cid

    found = await crud.find_one(
        "subscribers", workspace_id="tenant1", filter={"email": "a@b.co"}
    )
    assert found is not None
    assert found["workspace_id"] == "tenant1"
    assert found["user_id"] == "u1"
    assert found["id"] == cid


@pytest.mark.asyncio
async def test_tenant_isolation(crud):
    await crud.insert_one("items", {"name": "A"}, workspace_id="t2")
    await crud.insert_one("items", {"name": "B"}, workspace_id="t3")

    a = await crud.find("items", workspace_id="t2")
    assert len(a) == 1 and a[0]["name"] == "A"

    nobody = await crud.find_one(
        "items", workspace_id="t2", filter={"name": "B"}
    )
    assert nobody is None


@pytest.mark.asyncio
async def test_count_update_delete(crud):
    await crud.insert_many(
        "logs",
        [
            {"event": "click", "label": "a"},
            {"event": "click", "label": "b"},
            {"event": "view"},
        ],
        workspace_id="t4",
    )
    assert await crud.count("logs", workspace_id="t4") == 3

    ok = await crud.update_one(
        "logs", workspace_id="t4", filter={"label": "a"}, update={"$set": {"seen": True}}
    )
    assert ok
    updated = await crud.find_one(
        "logs", workspace_id="t4", filter={"label": "a"}
    )
    assert updated["seen"] is True

    deleted = await crud.delete_many("logs", workspace_id="t4")
    assert deleted == 3
    assert await crud.count("logs", workspace_id="t4") == 0


@pytest.mark.asyncio
async def test_aggregate_scopes(crud):
    await crud.insert_many(
        "events",
        [
            {"event": "click", "label": "x"},
            {"event": "click", "label": "x"},
            {"event": "view"},
        ],
        workspace_id="t5",
    )
    rows = await crud.aggregate(
        "events",
        workspace_id="t5",
        pipeline=[{"$group": {"_id": "$event", "n": {"$sum": 1}}}],
    )
    by_name = {r["_id"]: r["n"] for r in rows}
    assert by_name["click"] == 2
    assert by_name["view"] == 1