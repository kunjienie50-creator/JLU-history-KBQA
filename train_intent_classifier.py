import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import BertTokenizer, BertModel, AdamW, get_linear_schedule_with_warmup
import json
import random
from tqdm import tqdm
import os

# ==== 超参数 ====
MAX_LEN = 64
BATCH_SIZE = 32
EPOCHS = 5
LR = 2e-5
NUM_CLASSES = 11
PRETRAINED_MODEL_NAME = "D:/新建文件夹/辅修毕业论文/项目工程/意图识别/chinese-roberta-wwm-ext"
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


# ==== 数据集 ====
class IntentDataset(Dataset):
    def __init__(self, data, tokenizer, max_len):
        self.data = data
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        text = self.data[idx]["text"]
        label = self.data[idx]["label"]
        encoding = self.tokenizer.encode_plus(
            text,
            add_special_tokens=True,
            max_length=self.max_len,
            padding='max_length',
            truncation=True,
            return_attention_mask=True,
            return_tensors='pt'
        )
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }


# ==== 模型 ====
class BertTextCNNClassifier(nn.Module):
    def __init__(self, pretrained_model, num_classes):
        super(BertTextCNNClassifier, self).__init__()
        self.bert = BertModel.from_pretrained(pretrained_model)
        self.convs = nn.ModuleList([
            nn.Conv2d(1, 256, (k, self.bert.config.hidden_size)) for k in [2, 3, 4]
        ])
        self.dropout = nn.Dropout(0.3)
        self.fc = nn.Linear(256 * 3, num_classes)

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        x = outputs.last_hidden_state.unsqueeze(1)
        x = [torch.relu(conv(x)).squeeze(3) for conv in self.convs]
        x = [torch.max(pool, dim=2)[0] for pool in x]
        x = torch.cat(x, dim=1)
        x = self.dropout(x)
        x = self.fc(x)
        return x


# ==== 训练函数 ====
def train_epoch(model, data_loader, optimizer, scheduler, loss_fn):
    model.train()
    losses = []
    correct_predictions = 0

    for batch in tqdm(data_loader):
        input_ids = batch["input_ids"].to(DEVICE)
        attention_mask = batch["attention_mask"].to(DEVICE)
        labels = batch["labels"].to(DEVICE)

        outputs = model(input_ids, attention_mask)
        _, preds = torch.max(outputs, dim=1)
        loss = loss_fn(outputs, labels)

        correct_predictions += torch.sum(preds == labels)
        losses.append(loss.item())

        loss.backward()
        optimizer.step()
        scheduler.step()
        optimizer.zero_grad()

    return correct_predictions.double() / len(data_loader.dataset), sum(losses) / len(losses)


def eval_model(model, data_loader, loss_fn):
    model.eval()
    losses = []
    correct_predictions = 0

    with torch.no_grad():
        for batch in tqdm(data_loader):
            input_ids = batch["input_ids"].to(DEVICE)
            attention_mask = batch["attention_mask"].to(DEVICE)
            labels = batch["labels"].to(DEVICE)

            outputs = model(input_ids, attention_mask)
            _, preds = torch.max(outputs, dim=1)
            loss = loss_fn(outputs, labels)

            correct_predictions += torch.sum(preds == labels)
            losses.append(loss.item())

    return correct_predictions.double() / len(data_loader.dataset), sum(losses) / len(losses)


# ==== 主程序 ====
def main():
    # 加载数据
    with open('C:/Users/聂坤杰/PycharmProjects/KBQA/训练集数据.json', 'r', encoding='utf-8') as f:
        all_data = json.load(f)

    random.shuffle(all_data)
    split = int(0.8 * len(all_data))
    train_data = all_data[:split]
    val_data = all_data[split:]

    tokenizer = BertTokenizer.from_pretrained(PRETRAINED_MODEL_NAME)
    train_dataset = IntentDataset(train_data, tokenizer, MAX_LEN)
    val_dataset = IntentDataset(val_data, tokenizer, MAX_LEN)
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE)

    model = BertTextCNNClassifier(PRETRAINED_MODEL_NAME, NUM_CLASSES).to(DEVICE)

    optimizer = AdamW(model.parameters(), lr=LR)
    total_steps = len(train_loader) * EPOCHS
    scheduler = get_linear_schedule_with_warmup(optimizer, num_warmup_steps=0, num_training_steps=total_steps)
    loss_fn = nn.CrossEntropyLoss().to(DEVICE)

    best_acc = 0
    for epoch in range(EPOCHS):
        print(f"Epoch {epoch + 1}/{EPOCHS}")
        train_acc, train_loss = train_epoch(model, train_loader, optimizer, scheduler, loss_fn)
        print(f"Train loss {train_loss:.4f} accuracy {train_acc:.4f}")

        val_acc, val_loss = eval_model(model, val_loader, loss_fn)
        print(f"Validation loss {val_loss:.4f} accuracy {val_acc:.4f}")

        # 保存最优模型
        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(model.state_dict(), "best_model.bin")
            print("Saved best model.")


if __name__ == "__main__":
    main()
