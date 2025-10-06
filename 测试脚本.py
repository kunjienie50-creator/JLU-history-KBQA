import torch
import json
from transformers import BertTokenizer
from train_intent_classifier import BertTextCNNClassifier, MAX_LEN, PRETRAINED_MODEL_NAME, NUM_CLASSES, DEVICE
from tqdm import tqdm


def load_model(model_path):
    model = BertTextCNNClassifier(PRETRAINED_MODEL_NAME, NUM_CLASSES)
    model.load_state_dict(torch.load(model_path, map_location=DEVICE))
    model = model.to(DEVICE)
    model.eval()
    return model


def predict(text, model, tokenizer):
    encoding = tokenizer.encode_plus(
        text,
        add_special_tokens=True,
        max_length=MAX_LEN,
        padding='max_length',
        truncation=True,
        return_attention_mask=True,
        return_tensors='pt'
    )
    input_ids = encoding['input_ids'].to(DEVICE)
    attention_mask = encoding['attention_mask'].to(DEVICE)
    outputs = model(input_ids, attention_mask)
    _, prediction = torch.max(outputs, dim=1)
    return prediction.item()


def evaluate(model, tokenizer, test_data_path):
    with open(test_data_path, 'r', encoding='utf-8') as f:
        test_data = json.load(f)

    correct = 0
    total = len(test_data)

    for item in tqdm(test_data, desc="Evaluating"):
        text = item["text"]
        true_label = item["label"]
        pred_label = predict(text, model, tokenizer)
        if pred_label == true_label:
            correct += 1

    accuracy = correct / total
    print(f"\nTest set accuracy: {accuracy * 100:.2f}% ({correct}/{total})")


if __name__ == "__main__":
    # 路径
    TEST_DATA_PATH = './测试集数据.json'  # ←改成你实际测试集文件名

    # 加载模型和tokenizer
    tokenizer = BertTokenizer.from_pretrained(PRETRAINED_MODEL_NAME)
    model = load_model("best_model.bin")

    # 批量测试
    evaluate(model, tokenizer, TEST_DATA_PATH)
