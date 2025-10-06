# qa_pipeline.py

from predict_intent import predict, load_model  #
from text2cypher import generate_cypher  #
from neo4j_query import execute_cypher_query  #
from answer_generator import generate_answer  #
from transformers import BertTokenizer
from train_intent_classifier import BertTextCNNClassifier, MAX_LEN, PRETRAINED_MODEL_NAME, NUM_CLASSES, DEVICE

tokenizer = BertTokenizer.from_pretrained(PRETRAINED_MODEL_NAME)
model = load_model("best_model.bin")


def qa_pipeline(question_text):
    """
    输入：用户输入的问题（str）
    输出：最终回答（str）
    """

    try:
        # 第一步：意图识别
        intent_label = predict(question_text, model, tokenizer)
        print(f"[系统] 预测到的意图类别编号：{intent_label}")

        # 第二步：text2cypher生成
        cypher_query = generate_cypher(question_text, intent_label)
        print(f"[系统] 生成的Cypher查询语句：{cypher_query}")

        if not cypher_query:
            return "很抱歉，暂时无法理解你的问题。"

        # 第三步：执行Cypher查询
        query_results = execute_cypher_query(cypher_query)
        print(f"[系统] 查询到的结果：{query_results}")

        # 第四步：根据查询结果生成答案
        final_answer = generate_answer(intent_label, query_results)
        return final_answer

    except Exception as e:
        print(f"[系统错误] {e}")
        return "系统内部错误，请稍后重试。"


# --- 测试示例 ---
if __name__ == "__main__":
    while True:
        user_input = input("\n请输入你的问题（输入exit退出）：\n> ")
        if user_input.strip().lower() == "exit":
            print("感谢使用，再见！")
            break
        response = qa_pipeline(user_input)
        print(f"\n【答复】：{response}")
