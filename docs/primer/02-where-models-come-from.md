# Primer 02 — Where a Model Comes From

## The model to load

A model is a large array of numbers. Training wrote the array once, at a very large cost. Inference reads the array and never changes a value.

## The training background you need

Training starts with an architecture, which is a fixed arrangement of matrix multiplications. The numbers inside it, called weights, start as random values. The training loop runs the model over trillions of tokens of text, compares each prediction to the actual next token, and adjusts every weight to make the prediction slightly less wrong. This repeats for months on clusters of thousands of GPUs, and for a frontier model it costs on the order of a hundred million dollars.

The result is a checkpoint: the same architecture, with the random values replaced by about eight billion trained values for the 8B model in this tutorial. That is the whole artifact. There is no database of facts inside it and no code that stores knowledge. An 8B model in FP16 is 16.38 GB of numbers. This is all the training background the labs require.

## Why inference sets the economics

Training happens once, in one place. Inference happens every day, on many machines.

| | Training | Inference |
|---|---|---|
| How often | once per model | every token, for every user, every day |
| Where | one cluster of thousands of GPUs | laptops, phones, and servers |
| Weights | rewritten constantly | read only, never changed |
| Cost | very large, paid once | small per token, repeated without limit |

A one-time cost stays fixed no matter how many people use the model. The inference cost repeats for every token and every user, so it grows without limit. That is why the cost of deployed AI is set at inference time, and why this tutorial spends thirteen labs on reading weights and none on writing them.

## Everything after training is a change to the array

Because a checkpoint is an array of numbers, every method that improves a trained model is a change to that array.

- **Fine-tuning.** Run a small amount of additional training on new data. The array keeps its shape and the values shift.
- **Distillation.** Train a smaller model to match a larger model's outputs.
- **Quantization.** Keep the values in place and store each one in fewer bits.

Bonsai, the model under study, is quantization taken to its limit. It is a trained Qwen3 model whose weights were re-stored at about one bit each, which took the file from 16.38 GB to 1.15 GB with the architecture unchanged. No one retrained it from scratch. That is why Lab 08 can ask you to quantize a layer yourself with a page of Python. You perform the same kind of operation, on the same kind of array.

## Unload these misconceptions

- **A model is code plus data.** A model is one array of numbers. The runtime code around it is generic and replaceable, and the behavior comes entirely from the values.
- **Inference is a lighter version of training.** They are different processes. Training changes the array. Inference streams the unchanged array past the compute units, so its cost is moving bytes, not adjusting values.
- **You need training knowledge to reason about inference speed.** Inference speed is set by how many bytes move per token. How the bytes got their values does not affect how fast they move.
- **Quantization is compression, like zipping a file.** A zipped file is restored before use. Quantization is permanent. Each number is replaced by a lower-precision version, and the model computes on those directly. Lab 08 measures what that loses.

## Check the model loaded

1. What is a checkpoint, physically?
   *An array of about eight billion numbers, 16.38 GB in FP16, produced once by training.*
2. Why do inference costs, not training costs, decide the economics of deployed AI?
   *Training is paid once. Inference is paid per token, per user, for the life of the deployment.*
3. What is Bonsai, relative to Qwen3?
   *The same architecture, with the weights re-stored at about one bit each.*
4. Does inference ever change a weight?
   *No. It only reads them.*
