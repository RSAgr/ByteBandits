"""Exercise the MCP entry point without a model download or a live database."""

import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from mcp_server import mcp, search_algorand_knowledge
from rag.search import MODEL_NAME


class SearchTests(unittest.IsolatedAsyncioTestCase):
    async def test_tool_schema(self):
        tools = {tool.name: tool for tool in await mcp.list_tools()}
        schema = tools["search_algorand_knowledge"].inputSchema
        self.assertEqual(schema["required"], ["query"])
        self.assertEqual(schema["properties"]["top_k"]["default"], 5)

    def test_invalid_arguments_fail_before_loading_dependencies(self):
        for query, count, error in [("  ", 1, "query"), ("app", 0, "top_k"), ("app", 21, "top_k")]:
            with self.subTest(query=query, count=count), self.assertRaisesRegex(ValueError, error):
                search_algorand_knowledge(query, count)

    @patch("rag.search.load_dotenv")
    def test_search_binds_query_and_returns_ranked_records(self, _dotenv):
        encoder = MagicMock()
        encoder.return_value.encode.return_value.tolist.return_value = [0.25, -0.5]
        db = MagicMock()
        connection = db.connect.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        records = [{"id": 7, "metadata": {"source": "guide"}, "score": 0.8}]
        cursor.fetchall.return_value = records
        modules = {
            "sentence_transformers": SimpleNamespace(SentenceTransformer=encoder),
            "psycopg": db,
        }
        with patch.dict(sys.modules, modules):
            result = search_algorand_knowledge("  app's state  ", top_k=2)

        encoder.assert_called_once_with(MODEL_NAME)
        encoder.return_value.encode.assert_called_once_with("app's state")
        sql, params = cursor.execute.call_args.args
        self.assertNotIn("app's state", sql)
        self.assertEqual(params, ("app's state", 2, "[0.25,-0.5]", "[0.25,-0.5]", 2, 2))
        self.assertEqual(result, records)


if __name__ == "__main__":
    unittest.main()
