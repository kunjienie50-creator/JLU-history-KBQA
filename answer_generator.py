# answer_generator.py

def generate_answer(intent_label, query_results):
    """
    输入：
        intent_label：意图分类编号（int）
        query_results：查询到的结果（list of dicts）
    输出：
        final_answer：最终生成的答案（str）
    """

    if not query_results:
        return "很抱歉，未查询到相关内容。"

    if intent_label == 0:  # 人物履历类
        events = [record.get('e.name') for record in query_results if record.get('e.name')]
        events = list(filter(None, events))  # 去除空
        answer = "在校史中有如下相关事件：\n" + "\n".join([f"{i + 1}. {event}" for i, event in enumerate(events)])
        return answer

    elif intent_label == 1:  # 事件参与者类
        persons = [record.get('p.name') for record in query_results if record.get('p.name')]
        persons = list(filter(None, persons))
        answer = "参与者有：" + "、".join(persons)
        return answer

    elif intent_label == 2:  # 年度大事类
        events = [record.get('e.name') for record in query_results if record.get('e.name')]
        events = list(filter(None, events))
        answer = "该年发生的事件有：\n" + "\n".join([f"{i + 1}. {event}" for i, event in enumerate(events)])
        return answer

    elif intent_label == 3:  # 事件年份类
        years = [record.get('t.name') for record in query_results if record.get('t.name')]
        answer = f"发生年份是：{years[0]}" if years else "查询不到具体年份。"
        return answer

    elif intent_label == 4:  # 机构履历类
        events = [record.get('e.name') for record in query_results if record.get('e.name')]
        events = list(filter(None, events))
        answer = "参与的事件有：\n" + "\n".join([f"{i + 1}. {event}" for i, event in enumerate(events)])
        return answer

    elif intent_label == 5:  # 事件参与机构类
        organizations = [record.get('o.name') for record in query_results if record.get('o.name')]
        organizations = list(filter(None, organizations))
        answer = "参与机构有：" + "、".join(organizations)
        return answer

    elif intent_label == 6:  # 人物特定时间经历类
        events = [record.get('e.name') for record in query_results if record.get('e.name')]
        events = list(filter(None, events))
        answer = "参与的事件有：\n" + "\n".join([f"{i + 1}. {event}" for i, event in enumerate(events)])
        return answer

    elif intent_label == 7:  # 事件日期类
        dates = [record.get('e.日期') for record in query_results if record.get('e.日期')]
        answer = f"具体日期是：{dates[0]}" if dates else "查询不到具体日期。"
        return answer

    elif intent_label == 8:  # 事件内容类
        contents = [record.get('e.内容') for record in query_results if record.get('e.内容')]
        answer = f"事件内容是：{contents[0]}" if contents else "查询不到具体内容。"
        return answer

    elif intent_label == 9:  # 校领导查询类
        # 特别注意：有两种情况：查校长还是查书记
        contents = [record.get('s.时任校长') for record in query_results if record.get('s.时任校长')]
        answer = f"时任校长是：{contents[0]}" if contents else "查询不到具体内容。"
        return answer

    elif intent_label == 10:  # 其他问题无法回答
        return "很抱歉，目前系统暂时无法回答这个问题，请换个问法试试哦。"

    else:
        return "未识别的意图类别。"


# --- 测试示例 ---
if __name__ == "__main__":
    # 测试示例
    fake_results = [{'s.时任校长': '刘中树'}]
    print(generate_answer(9, fake_results))
