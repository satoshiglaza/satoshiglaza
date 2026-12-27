# SGLAZ Library · local AI

A starting list for running inference on your own machine. Links checked December 27, 2026. Each link goes to the project, with setup instructions and source. These are local options, with no hosted trial or monthly quota in the examples. Hardware, electricity, hosting and some model licenses can cost money. No service account is required for the local engines with public, ungated weights. Model providers may require an account for gated files.

| Instead of paying for | Try | What limits you |
|---|---|---|
| A hosted chat assistant | [Ollama](https://github.com/ollama/ollama) in local mode | Model size, available memory and context length. Cloud models have separate terms. |
| A transcription API | [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | Download a compatible model. CPU speed determines turnaround. |
| A hosted LLM endpoint | [llama.cpp](https://github.com/ggml-org/llama.cpp) and its local server | Choose a compatible GGUF model. Larger contexts use more memory. |
| An image-generation subscription | [Stable Diffusion web UI](https://github.com/AUTOMATIC1111/stable-diffusion-webui) | GPU memory and generation time. Check the checkpoint license before commercial use. |

For a first comparison, give two models the same short public sample. Record the model version, hardware, runtime and one specific failure. Keep private recordings and customer data out of examples.
