# text2cypher.py

import csv
import os


# --- 读取实体词典 ---
def load_entity_dict(file_path):
    """从csv文件中读取实体词典"""
    entities = []
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if row:
                    entities.append(row[0].strip())
    else:
        print(f"Warning: 词典文件 {file_path} 不存在")
    return entities


# 预设实体词典文件路径
人物词典文件 = "./data/人物词典.csv"
事件词典文件 = "./data/事件词典.csv"
机构词典文件 = "./data/组织机构词典.csv"
时间词典文件 = "./data/年份词典.csv"

# 加载词典
人物词典 = load_entity_dict(人物词典文件)
事件词典 = load_entity_dict(事件词典文件)
机构词典 = load_entity_dict(机构词典文件)
时间词典 = load_entity_dict(时间词典文件)

# --- 预设Cypher查询模板 ---
cypher_templates = {
    0: 'MATCH (p:人物 {name: "$人物名"})-[:参与]->(e:事件) RETURN e.name',
    1: 'MATCH (e:事件 {name: "$事件名"})<-[:参与]-(p:人物) RETURN p.name',
    2: 'MATCH (e:事件)-[:发生于]->(t:年份 {name: "$年份"}) RETURN e.name',
    3: 'MATCH (e:事件 {name: "$事件名"})-[:发生于]->(t:年份) RETURN t.name',
    4: 'MATCH (o:组织机构 {name: "$机构名"})-[:参与]->(e:事件) RETURN e.name',
    5: 'MATCH (e:事件 {name: "$事件名"})<-[:参与]-(o:组织机构) RETURN o.name',
    6: 'MATCH (p:人物 {name: "$人物名"})-[:参与]->(e:事件)-[:发生于]->(t:年份 {name: "$年份"}) RETURN e.name',
    7: 'MATCH (e:事件 {name: "$事件名"}) RETURN e.日期',
    8: 'MATCH (e:事件 {name: "$事件名"}) RETURN e.内容',
    9: {  # 校长/书记问题
        '校长': 'MATCH (s:年份 {name: "$年份"}) RETURN s.时任校长',
    },
    10: None  # 无法回答
}


# --- 实体匹配函数 ---
def find_entity(text, entity_list):
    """在文本中查找词典里的实体"""
    for entity in entity_list:
        if entity in text:
            return entity
    return None


# --- 核心逻辑：生成Cypher ---
def generate_cypher(text, label):
    """
    中间步骤核心函数
    输入：上游 text 问句 和 label 意图编号
    输出：生成的 cypher_query，供下游查询模块调用
    """

    if label == 10:
        return None  # 无法回答

    # 四类实体检索
    person = find_entity(text, 人物词典)
    event = find_entity(text, 事件词典)
    organization = find_entity(text, 机构词典)
    year = find_entity(text, 时间词典)

    cypher = cypher_templates.get(label)

    if cypher is None:
        return None

    # 特殊处理校领导查询
    if label == 9:
        if "校长" in text:
            cypher = cypher['校长']
        elif "书记" in text:
            cypher = cypher['书记']
        else:
            return None

    # 填充实体
    if "$人物名" in cypher and person:
        cypher = cypher.replace("$人物名", person)
    if "$事件名" in cypher and event:
        cypher = cypher.replace("$事件名", event)
    if "$机构名" in cypher and organization:
        cypher = cypher.replace("$机构名", organization)
    if "$年份" in cypher and year:
        cypher = cypher.replace("$年份", year.replace("年", ""))  # 去掉"年"

    return cypher


# --- 示例测试入口 ---
if __name__ == "__main__":
    # 假设上游模型给了输入
    sample_text = "唐敖庆在校期间有哪些突出表现？"
    sample_label = 0

    cypher_query = generate_cypher(sample_text, sample_label)

    if cypher_query:
        print("生成的Cypher查询语句：")
        print(cypher_query)
    else:
        print("无法生成Cypher语句，请检查输入。")
