"""Create isolated fixed sources and serializable interface-only diffs."""
import difflib
import os
import shutil
from pathlib import Path

root=Path(os.environ["FIX_ROOT"])
w=Path(os.environ["w"])
if not (root/"work").exists():
    shutil.copytree(w/"work",root/"work",symlinks=True,ignore=shutil.ignore_patterns("outputs","__pycache__"))

files={}
def patch(repo,rel,label,replacements):
    f=root/"work"/repo/rel
    old=files.get(f,(w/"work"/repo/rel).read_bytes().decode())
    new=old
    for a,b,want in replacements:
        assert new.count(a)==want,(rel,label,a[:100],new.count(a),want)
        new=new.replace(a,b)
    prefix=repo+"/"+rel
    target=root/"patches"/(label+".patch")
    target.write_text("".join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),"a/"+prefix,"b/"+prefix,n=0)))
    f.parent.mkdir(parents=True,exist_ok=True)
    if f.is_symlink():
        f.unlink()
    f.write_text(new)
    files[f]=new
    if f.suffix==".py":
        compile(new,str(f),"exec")
cw="CW-GRPO"
gi="verl-agent"
schemas="verl/workers/rollout/schemas.py"
patch(cw,schemas,"01-message-dict",[
    ("        raw_prompt = processing_class.apply_chat_template(\n            messages,",
     "        template_messages = [msg.model_dump(exclude_none=True) if isinstance(msg, Message) else msg for msg in messages]\n        raw_prompt = processing_class.apply_chat_template(\n            template_messages,",1)])
patch(cw,schemas,"02-text-processor",[
    ("from transformers import PreTrainedTokenizer, PreTrainedTokenizerFast, ProcessorMixin",
     "from transformers import PreTrainedTokenizer, PreTrainedTokenizerBase, PreTrainedTokenizerFast, ProcessorMixin",1),
    ("        if isinstance(processing_class, PreTrainedTokenizer) or isinstance(processing_class, PreTrainedTokenizerFast):",
     "        if isinstance(processing_class, PreTrainedTokenizerBase) and not isinstance(processing_class, ProcessorMixin):",1),
    ('        model_inputs = dict(model_inputs)\n        if return_dict:',
     '        model_inputs = dict(model_inputs)\n        if not any(multi_modal_data.values()):\n            model_inputs = {k: model_inputs[k] for k in ("input_ids", "attention_mask")}\n        if return_dict:',1)])
a="        new_position_ids = self._get_position_ids("
specific_types=[
    ("import os\n","import os\nimport re\n",1),
    ("from pydantic import BaseModel, ConfigDict, model_validator","from pydantic import BaseModel, ConfigDict, Field, model_validator",1),
    ("    use_inference_chat_template: bool\n","    canonical_qwen35: bool = False\n    canonical_initial_ids: Optional[torch.Tensor] = None\n    initial_message_count: int = 0\n    chat_template_kwargs: dict[str, Any] = Field(default_factory=dict)\n    use_inference_chat_template: bool\n",1),
    ('        multi_modal_data = values["multi_modal_data"]\n','        multi_modal_data = values["multi_modal_data"]\n        values["initial_message_count"] = len(messages)\n        chat_kwargs = values.get("chat_template_kwargs", {})\n',1),
    ('            tokenize=True,\n        )\n        if (','            tokenize=True,\n            chat_template_kwargs=chat_kwargs,\n        )\n        if (',1),
    ('            tokenization_dict_with_prompt = cls._handle_apply_chat_template(', '            tokenization_dict_with_prompt = cls._handle_apply_chat_template(',1),
    ('                return_dict=True,\n            )\n\n            values["input_ids"]','                return_dict=True,\n                chat_template_kwargs=chat_kwargs,\n            )\n\n            values["input_ids"]',1),
    ('        values["prompt_ids"], values["prompt_attention_mask"] = values["input_ids"], values["attention_mask"]',
     '        values["prompt_ids"], values["prompt_attention_mask"] = values["input_ids"], values["attention_mask"]\n        if values.get("canonical_qwen35") and not any(multi_modal_data.values()):\n            values["canonical_initial_ids"] = values["input_ids"].clone()',1),
    ('            tokenize=True,\n        ).shape[-1]','            tokenize=True,\n            chat_template_kwargs=chat_kwargs,\n        ).shape[-1]',2),
    ('        return_dict: bool = False,\n    ):','        return_dict: bool = False,\n        chat_template_kwargs: Optional[dict[str, Any]] = None,\n    ):',1),
    ('            template_messages, tools=tools, add_generation_prompt=add_generation_prompt, tokenize=False','            template_messages, tools=tools, add_generation_prompt=add_generation_prompt, tokenize=False,\n            **(chat_template_kwargs or {}),',1),
    ('    def get_generation_prompt_ids(', (root/"code/canonical.inc").read_text()+'    def get_generation_prompt_ids(',1),
    ('        generation_prompt_ids = (\n','        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=True)\n            return self.input_ids.squeeze(0).tolist()\n        generation_prompt_ids = (\n',1),
    ('                add_generation_prompt=True,\n                tokenize=True,\n            )\n            return generation_prompt_ids','                add_generation_prompt=True,\n                tokenize=True,\n                chat_template_kwargs=self.chat_template_kwargs,\n            )\n            return generation_prompt_ids',1),
    ('        self.messages.append(Message(role="user", content=content))\n','        self.messages.append(Message(role="user", content=content))\n        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=False)\n            return\n',1),
    ('        self.messages.append(Message(role="assistant", content=content, tool_calls=tool_calls))\n','        self.messages.append(Message(role="assistant", content=content, tool_calls=tool_calls))\n        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=False)\n            return\n',1),
    ('            processing_class, messages, multi_modal_data={}, tools=tools, add_generation_prompt=False, tokenize=True\n',
     '            processing_class, messages, multi_modal_data={}, tools=tools, add_generation_prompt=False, tokenize=True,\n            chat_template_kwargs=self.chat_template_kwargs,\n',2),
    ('        # We just passed the new multi-modal data to the chat template to update the input_ids.\n','        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=False)\n            return\n\n        # We just passed the new multi-modal data to the chat template to update the input_ids.\n',1),
    ('            multi_modal_data=delta_multi_modal_data,\n            tools=tools,\n            add_generation_prompt=False,\n            tokenize=True,\n            return_dict=True,\n','            multi_modal_data=delta_multi_modal_data,\n            tools=tools,\n            add_generation_prompt=False,\n            tokenize=True,\n            return_dict=True,\n            chat_template_kwargs=self.chat_template_kwargs,\n',1),
    ('        self._remove_generation_prompt_ids_if_present()\n\n        self.response_ids',
     '        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=False,\n                                    include_final_eos=finish_reason_type != FinishReasonTypeEnum.LENGTH)\n        else:\n            self._remove_generation_prompt_ids_if_present()\n\n        self.response_ids',1),
    ('                return_dict=True,\n            )\n            full_prompt_ids','                return_dict=True,\n                chat_template_kwargs=self.chat_template_kwargs,\n            )\n            full_prompt_ids',1),
]
patch(cw,schemas,"03-reconcile-qwen35",specific_types)

roll="verl/workers/rollout/sglang_rollout/sglang_rollout.py"
patch(cw,roll,"04-rollout-template-config",[
    ('                content_ids = output["output_ids"]\n                    content = self.processing_class.decode(content_ids, skip_special_tokens=True)',
     '                content_ids = output["output_ids"]\n                    if _req._canonical_text():\n                        tok = getattr(self.processing_class, "tokenizer", self.processing_class)\n                        terminal_ids = {tok.convert_tokens_to_ids(mark) for mark in ("<|im_end|>", "<|endoftext|>")}\n                        visible_ids = list(content_ids)\n                        while visible_ids and visible_ids[-1] in terminal_ids:\n                            visible_ids.pop()\n                        content = self.processing_class.decode(visible_ids, skip_special_tokens=False)\n                    else:\n                        content = self.processing_class.decode(content_ids, skip_special_tokens=True)',1),
    ('                use_inference_chat_template=self.config.multi_turn.use_inference_chat_template,',
     '                canonical_qwen35=getattr(self.model_config.hf_config, "model_type", None) == "qwen3_5",\n                chat_template_kwargs=(\n                    {"enable_thinking": self.config.multi_turn.enable_thinking}\n                    if self.config.multi_turn.enable_thinking is not None else {}\n                ),\n                use_inference_chat_template=self.config.multi_turn.use_inference_chat_template,',1)])
patch(cw,"verl/workers/config/rollout.py","05-rollout-dataclass",[
    ('    use_inference_chat_template: bool = False','    enable_thinking: Optional[bool] = None\n    use_inference_chat_template: bool = False',1)])
patch(cw,"verl/trainer/config/rollout/rollout.yaml","06-config-one-setting",[
    ('  use_inference_chat_template: False','  enable_thinking: \x24{oc.select:data.apply_chat_template_kwargs.enable_thinking,null}\n  use_inference_chat_template: False',1)])
patch(gi,"verl/utils/dataset/rl_dataset.py","07-gigpo-preprocessing",[
    ('        self.config = config\n','        self.config = config\n        self.apply_chat_template_kwargs = dict(config.get("apply_chat_template_kwargs", {}))\n',1),
    ('                lambda doc: len(tokenizer.apply_chat_template(doc[prompt_key], add_generation_prompt=True)) <= self.max_prompt_length,',
     '                lambda doc: len(tokenizer.apply_chat_template(\n                    doc[prompt_key], add_generation_prompt=True, return_dict=False,\n                    **self.apply_chat_template_kwargs,\n                )) <= self.max_prompt_length,',1),
    ('apply_chat_template(messages, add_generation_prompt=True, tokenize=False)',
     'apply_chat_template(messages, add_generation_prompt=True, tokenize=False, **self.apply_chat_template_kwargs)',2)])
print("FIX_PATCHES",len(list((root/"patches").glob("*.patch"))))
