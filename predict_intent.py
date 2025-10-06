import torch
from transformers import BertTokenizer
from train_intent_classifier import BertTextCNNClassifier, MAX_LEN, PRETRAINED_MODEL_NAME, NUM_CLASSES, DEVICE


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


if __name__ == "__main__":
    tokenizer = BertTokenizer.from_pretrained(PRETRAINED_MODEL_NAME)
    model = load_model("best_model.bin")

    while True:
        query = input("请输入问题（q退出）：")
        if query.lower() == 'q':
            break
        pred = predict(query, model, tokenizer)
        print(f"意图类别编号：{pred}")
