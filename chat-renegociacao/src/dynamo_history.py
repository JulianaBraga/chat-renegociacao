from __future__ import annotations

import time
import uuid
from typing import List, Optional

import boto3
from boto3.dynamodb.conditions import Key
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage


class DynamoDBChatMessageHistory(BaseChatMessageHistory):
    """Persist chat messages in an Amazon DynamoDB table.

    Table schema (recommended):
      - Partition key (string): defaults to "SessionId"
      - Sort key (string): defaults to "MessageId"
      - Optional TTL attribute (number): epoch seconds

    Each message item will have attributes:
      - partition_key: session_id
      - sort_key: sortable unique id (millis timestamp + uuid)
      - Role: "human" | "ai" | other
      - Content: message string
    """

    def __init__(
        self,
        *,
        table_name: str,
        session_id: str,
        partition_key: str = "SessionId",
        sort_key: str = "MessageId",
        ttl_attribute: Optional[str] = None,
        ttl_seconds: Optional[int] = None,
        region_name: Optional[str] = None
    ) -> None:
        self._table_name = table_name
        self._session_id = session_id
        self._pk = partition_key
        self._sk = sort_key
        self._ttl_attr = ttl_attribute
        self._ttl_seconds = ttl_seconds

        self._dynamodb = boto3.resource(
            "dynamodb", region_name=region_name
        )
        self._table = self._dynamodb.Table(self._table_name)

    # --- BaseChatMessageHistory API ---
    @property
    def messages(self) -> List[BaseMessage]:
        items: List[dict] = []
        last_evaluated_key = None
        while True:
            if last_evaluated_key:
                resp = self._table.query(
                    KeyConditionExpression=Key(self._pk).eq(self._session_id),
                    ExclusiveStartKey=last_evaluated_key,
                    ScanIndexForward=True,
                )
            else:
                resp = self._table.query(
                    KeyConditionExpression=Key(self._pk).eq(self._session_id),
                    ScanIndexForward=True,
                )
            items.extend(resp.get("Items", []))
            last_evaluated_key = resp.get("LastEvaluatedKey")
            if not last_evaluated_key:
                break

        chat_messages: List[BaseMessage] = []
        for it in items:
            role = it.get("Role")
            content = it.get("Content", "")
            if role == "human":
                chat_messages.append(HumanMessage(content=content))
            elif role == "ai":
                chat_messages.append(AIMessage(content=content))
            else:
                chat_messages.append(HumanMessage(content=content))
        return chat_messages

    def add_message(self, message: BaseMessage) -> None:
        role = getattr(message, "type", None) or "human"
        if role not in {"human", "ai"}:
            role = "human"

        millis = int(time.time() * 1000)
        message_id = f"{millis:013d}#{uuid.uuid4().hex}"

        item = {
            self._pk: self._session_id,
            self._sk: message_id,
            "Role": role,
            "Content": message.content if hasattr(message, "content") else str(message),
        }
        if self._ttl_attr and self._ttl_seconds:
            item[self._ttl_attr] = int(time.time()) + int(self._ttl_seconds)

        self._table.put_item(Item=item)

    def add_user_message(self, message: str) -> None:
        self.add_message(HumanMessage(content=message))

    def add_ai_message(self, message: str) -> None:
        self.add_message(AIMessage(content=message))

    def clear(self) -> None:
        keys: List[dict] = []
        last_evaluated_key = None
        while True:
            if last_evaluated_key:
                resp = self._table.query(
                    KeyConditionExpression=Key(self._pk).eq(self._session_id),
                    ExclusiveStartKey=last_evaluated_key,
                    ProjectionExpression=f"{self._pk}, {self._sk}",
                )
            else:
                resp = self._table.query(
                    KeyConditionExpression=Key(self._pk).eq(self._session_id),
                    ProjectionExpression=f"{self._pk}, {self._sk}",
                )
            keys.extend(resp.get("Items", []))
            last_evaluated_key = resp.get("LastEvaluatedKey")
            if not last_evaluated_key:
                break

        if not keys:
            return

        with self._table.batch_writer() as batch:
            for k in keys:
                batch.delete_item(Key={self._pk: k[self._pk], self._sk: k[self._sk]})

