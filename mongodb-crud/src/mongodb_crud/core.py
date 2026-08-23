"""Core MongoCRUD client with multi-tenant (workspace_id / user_id) scoping."""

from __future__ import annotations

from typing import Any, Iterable, List, Mapping, Optional, Sequence, Union

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING, IndexModel

__all__ = ["MongoCRUD"]


class MongoCRUD:
    """Async CRUD helper for MongoDB Atlas.

    Every document is scoped to a ``workspace_id`` and an optional
    ``user_id``. Writes inject those fields automatically and reads,
    updates and deletes always filter by them, so tenants can never
    see each other's data.

    Example:
        >>> crud = await MongoCRUD.connect(uri, db_name="app")
        >>> await crud.insert_one("subscribers", {"email": "a@b.co"}, workspace_id="tenant1")
    """

    def __init__(self, uri: str, db_name: str, **timeouts: int) -> None:
        self._client = AsyncIOMotorClient(uri, **timeouts)
        self._db = self._client[db_name]

    @classmethod
    async def connect(
        cls,
        uri: str,
        db_name: str,
        server_selection_timeout_ms: int = 5000,
        connect_timeout_ms: int = 5000,
        socket_timeout_ms: int = 10000,
    ) -> "MongoCRUD":
        """Create a client and verify connectivity with a ``ping``."""
        crud = cls(
            uri,
            db_name,
            serverSelectionTimeoutMS=server_selection_timeout_ms,
            connectTimeoutMS=connect_timeout_ms,
            socketTimeoutMS=socket_timeout_ms,
        )
        await crud.ping()
        return crud

    def close(self) -> None:
        """Close the underlying connection pool."""
        self._client.close()

    @property
    def client(self) -> AsyncIOMotorClient:
        """The underlying Motor client."""
        return self._client

    @property
    def db(self):
        """The configured database."""
        return self._db

    async def ping(self) -> dict:
        """Return ``{"ok": True}`` if MongoDB is reachable."""
        return await self._client.admin.command("ping")

    def collection(self, name: str):
        """Return a scoped collection handle (raw Motor collection)."""
        return self._db[name]

    @staticmethod
    def _doc_id(doc: Mapping[str, Any]) -> dict:
        """Convert ``_id`` to a string ``id`` key and return a plain dict."""
        out = dict(doc)
        out["id"] = str(out.pop("_id"))
        return out

    @staticmethod
    def _scope(workspace_id: str, user_id: Optional[str]) -> dict:
        scope: dict = {"workspace_id": workspace_id}
        if user_id is not None:
            scope["user_id"] = user_id
        return scope

    @staticmethod
    def _scope_filter(
        workspace_id: str, user_id: Optional[str] = None, extra: Optional[Mapping[str, Any]] = None
    ) -> dict:
        f = {"workspace_id": workspace_id}
        if user_id is not None:
            f["user_id"] = user_id
        if extra:
            f.update(dict(extra))
        return f

    # ── writes ───────────────────────────────────────────────────────────

    async def insert_one(
        self,
        collection: str,
        document: Mapping[str, Any],
        workspace_id: str,
        user_id: Optional[str] = None,
    ) -> str:
        """Insert one document, auto-scoping it. Returns the new ``id``."""
        doc = dict(document)
        doc.update(self._scope(workspace_id, user_id))
        result = await self._db[collection].insert_one(doc)
        return str(result.inserted_id)

    async def insert_many(
        self,
        collection: str,
        documents: Sequence[Mapping[str, Any]],
        workspace_id: str,
        user_id: Optional[str] = None,
    ) -> List[str]:
        """Insert many documents, auto-scoping each. Returns inserted ids."""
        scope = self._scope(workspace_id, user_id)
        docs = [{**dict(d), **scope} for d in documents]
        if not docs:
            return []
        result = await self._db[collection].insert_many(docs)
        return [str(i) for i in result.inserted_ids]

    async def replace_one(
        self,
        collection: str,
        document: Mapping[str, Any],
        workspace_id: str,
        user_id: Optional[str] = None,
        upsert: bool = True,
    ) -> str:
        """Replace (or upsert) one scoped document. Returns its ``id``."""
        doc = dict(document)
        scope = self._scope(workspace_id, user_id)
        doc.update(scope)
        result = await self._db[collection].replace_one(scope, doc, upsert=upsert)
        if result.upserted_id is not None:
            return str(result.upserted_id)
        return str(doc.get("id", "")) if doc.get("id") else str(doc.get("_id", ""))

    # ── reads ────────────────────────────────────────────────────────────

    async def find_one(
        self,
        collection: str,
        workspace_id: str,
        filter: Optional[Mapping[str, Any]] = None,
        user_id: Optional[str] = None,
        **kwargs: Any,
    ) -> Optional[dict]:
        """Find a single scoped document, or ``None``."""
        doc = await self._db[collection].find_one(
            self._scope_filter(workspace_id, user_id, filter), **kwargs
        )
        return self._doc_id(doc) if doc else None

    async def find(
        self,
        collection: str,
        workspace_id: str,
        filter: Optional[Mapping[str, Any]] = None,
        user_id: Optional[str] = None,
        limit: int = 100,
        skip: int = 0,
        sort: Optional[Union[str, Sequence[tuple]]] = None,
        **kwargs: Any,
    ) -> List[dict]:
        """Find scoped documents.

        ``sort`` accepts either a Mongo sort list like
        ``[("created_at", -1)]`` or a string with an optional leading
        ``-`` (e.g. ``"-created_at"``).
        """
        cursor = (
            self._db[collection]
            .find(self._scope_filter(workspace_id, user_id, filter), **kwargs)
            .skip(skip)
            .limit(limit)
        )
        if isinstance(sort, str):
            field = sort.lstrip("-")
            direction = DESCENDING if sort.startswith("-") else ASCENDING
            cursor = cursor.sort(field, direction)
        elif sort:
            cursor = cursor.sort(sort)
        return [self._doc_id(d) for d in await cursor.to_list(length=limit)]

    async def count(
        self,
        collection: str,
        workspace_id: str,
        filter: Optional[Mapping[str, Any]] = None,
        user_id: Optional[str] = None,
    ) -> int:
        """Count scoped documents."""
        return await self._db[collection].count_documents(
            self._scope_filter(workspace_id, user_id, filter)
        )

    # ── updates / deletes ────────────────────────────────────────────────

    async def update_one(
        self,
        collection: str,
        workspace_id: str,
        filter: Mapping[str, Any],
        update: Mapping[str, Any],
        user_id: Optional[str] = None,
        upsert: bool = False,
    ) -> bool:
        """Update one scoped document. Returns True if a doc was matched."""
        result = await self._db[collection].update_one(
            self._scope_filter(workspace_id, user_id, filter),
            update,
            upsert=upsert,
        )
        return result.matched_count > 0 or result.upserted_id is not None

    async def update_many(
        self,
        collection: str,
        workspace_id: str,
        filter: Mapping[str, Any],
        update: Mapping[str, Any],
        user_id: Optional[str] = None,
    ) -> int:
        """Update many scoped documents. Returns the modified count."""
        result = await self._db[collection].update_many(
            self._scope_filter(workspace_id, user_id, filter), update
        )
        return result.modified_count

    async def delete_one(
        self,
        collection: str,
        workspace_id: str,
        filter: Mapping[str, Any],
        user_id: Optional[str] = None,
    ) -> bool:
        """Delete one scoped document. Returns True if a doc was deleted."""
        result = await self._db[collection].delete_one(
            self._scope_filter(workspace_id, user_id, filter)
        )
        return result.deleted_count > 0

    async def delete_many(
        self,
        collection: str,
        workspace_id: str,
        filter: Optional[Mapping[str, Any]] = None,
        user_id: Optional[str] = None,
    ) -> int:
        """Delete many scoped documents. Returns the deleted count."""
        result = await self._db[collection].delete_many(
            self._scope_filter(workspace_id, user_id, filter)
        )
        return result.deleted_count

    # ── aggregation ──────────────────────────────────────────────────────

    async def aggregate(
        self,
        collection: str,
        workspace_id: str,
        pipeline: Sequence[Mapping[str, Any]],
        user_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[dict]:
        """Run an aggregation pipeline, auto-prefixing a workspace match."""
        match: dict = {"$match": {"workspace_id": workspace_id}}
        if user_id is not None:
            match["$match"]["user_id"] = user_id
        cursor = self._db[collection].aggregate([match, *pipeline])
        return await cursor.to_list(length=limit)

    # ── indexes ──────────────────────────────────────────────────────────

    async def ensure_indexes(
        self,
        collection: str,
        indexes: Sequence[IndexModel],
    ) -> List[str]:
        """Create indexes if missing. Returns index names."""
        return await self._db[collection].create_indexes(list(indexes))

    async def ensure_tenant_indexes(self, collection: str) -> List[str]:
        """Create the standard multi-tenant indexes for a collection."""
        return await self.ensure_indexes(
            collection,
            [
                IndexModel([("workspace_id", ASCENDING), ("created_at", DESCENDING)]),
                IndexModel(
                    [("workspace_id", ASCENDING), ("user_id", ASCENDING), ("created_at", DESCENDING)]
                ),
            ],
        )
