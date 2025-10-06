# neo4j_query.py
from py2neo import Graph

# 数据库连接信息（根据你的配置来）
graph = Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))


def execute_cypher_query(cypher_query):
    """
    执行Cypher查询，并返回结果列表
    """
    try:
        data = graph.run(cypher_query)

        results = []
        for record in data:
            results.append(dict(record))  # 每个record转成dict加到列表中

        return results

    except Exception as e:
        print(f"[查询错误] {e}")
        return []
