"""Optional smoke SFT, not executed during packaging. Install torch/trl/peft/datasets first.
The dataset is tiny and intended only to demonstrate wiring, not useful model quality.
"""
from datasets import load_dataset
from peft import LoraConfig
from trl import SFTTrainer,SFTConfig

def main():
    data=load_dataset('json',data_files='examples/sft.jsonl',split='train')
    args=SFTConfig(output_dir='checkpoints/sft',max_steps=10,per_device_train_batch_size=1,gradient_accumulation_steps=4,learning_rate=5e-5,logging_steps=1,report_to='none',completion_only_loss=True)
    trainer=SFTTrainer(model='Qwen/Qwen3-0.6B',args=args,train_dataset=data,peft_config=LoraConfig(r=8,lora_alpha=16,task_type='CAUSAL_LM',target_modules=['q_proj','v_proj']))
    trainer.train(); trainer.save_model('checkpoints/sft')
if __name__=='__main__': main()
