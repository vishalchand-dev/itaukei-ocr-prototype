from __future__ import annotations

import json
from pathlib import Path

from pacific_ocr.config import load_config, resolve_project_path
from pacific_ocr.utils.files import ensure_dir


def train_lora(
    *,
    corpus_path: str | Path = "data/corpus/itaukei_corpus.jsonl",
    output_dir: str | Path = "data/models/itaukei-lora",
) -> None:
    """Fine-tune a small causal LM adapter. Install optional LLM dependencies first."""
    try:
        import torch
        from datasets import load_dataset
        from peft import LoraConfig, TaskType, get_peft_model
        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            DataCollatorForLanguageModeling,
            Trainer,
            TrainingArguments,
        )
    except ImportError as exc:
        raise RuntimeError(
            "LLM dependencies are missing. Run: .\\scripts\\setup_windows.ps1 -InstallLLM"
        ) from exc

    config = load_config()
    llm = config["llm"]
    corpus = resolve_project_path(corpus_path)
    output = resolve_project_path(output_dir)
    ensure_dir(output)

    if not corpus.exists() or corpus.stat().st_size == 0:
        raise FileNotFoundError(f"Approved corpus not found or empty: {corpus}")

    dataset = load_dataset("json", data_files=str(corpus), split="train")
    if len(dataset) < 10:
        raise ValueError("The approved corpus has fewer than 10 documents. Build and review a more meaningful corpus first.")

    model_name = llm["base_model"]
    tokenizer = AutoTokenizer.from_pretrained(model_name, use_fast=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(model_name)
    model.config.pad_token_id = tokenizer.pad_token_id

    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=int(llm["lora_rank"]),
        lora_alpha=int(llm["lora_alpha"]),
        lora_dropout=float(llm["lora_dropout"]),
        target_modules=["q_proj", "v_proj"],
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    def tokenize(batch: dict[str, list[str]]) -> dict[str, list[list[int]]]:
        return tokenizer(
            batch["text"],
            truncation=True,
            max_length=int(llm["max_length"]),
        )

    tokenized = dataset.map(tokenize, batched=True, remove_columns=dataset.column_names)
    training_args = TrainingArguments(
        output_dir=str(output),
        num_train_epochs=float(llm["epochs"]),
        learning_rate=float(llm["learning_rate"]),
        per_device_train_batch_size=int(llm["train_batch_size"]),
        gradient_accumulation_steps=int(llm["gradient_accumulation_steps"]),
        logging_steps=5,
        save_strategy="epoch",
        report_to="none",
        fp16=torch.cuda.is_available(),
        optim="adamw_torch",
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized,
        data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    )
    trainer.train()
    trainer.save_model(str(output))
    tokenizer.save_pretrained(str(output))

    metadata = {
        "base_model": model_name,
        "corpus": str(corpus),
        "documents": len(dataset),
        "note": "This is an experimental adapter. Evaluate with fluent iTaukei speakers before any use or release.",
    }
    (output / "training_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
