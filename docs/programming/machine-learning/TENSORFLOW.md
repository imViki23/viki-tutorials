## Examples

### GPU test

```python
import tensorflow as tf;

print('TF:', tf.__version__);
print('Built with CUDA:', tf.test.is_built_with_cuda());
print('GPUs:', tf.config.list_physical_devices('GPU'))

```

### Digit recognition

```python
# train.py
import numpy as np
from tensorflow import keras
from tensorflow.keras import layers

# 1. Load MNIST dataset (28x28 grayscale images, labels 0-9)
(x_train, y_train), (x_test, y_test) = keras.datasets.mnist.load_data()

# 2. Normalize pixel values to [0, 1] and add channel dimension: (N, 28, 28, 1)
x_train = (x_train.astype("float32") / 255.0)[..., np.newaxis]
x_test = (x_test.astype("float32") / 255.0)[..., np.newaxis]

# 3. Build CNN model
model = keras.Sequential(
    [
        keras.Input(shape=(28, 28, 1)),
        layers.Conv2D(32, kernel_size=3, activation="relu"),
        layers.MaxPooling2D(pool_size=2),
        layers.Conv2D(64, kernel_size=3, activation="relu"),
        layers.MaxPooling2D(pool_size=2),
        layers.Flatten(),
        layers.Dropout(0.3),
        layers.Dense(10, activation="softmax"),
    ]
)

model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)

# 4. Train and save in .keras format
model.fit(x_train, y_train, batch_size=128, epochs=5, validation_split=0.1)

test_loss, test_acc = model.evaluate(x_test, y_test, verbose=0)
print(f"Test accuracy: {test_acc:.4f} (loss: {test_loss:.4f})")

model.save("digit_model.keras")
print("Saved digit_model.keras")
```

```python
# test.py
# import numpy as np
from PIL import Image
from tensorflow import keras

# 1. Load saved .keras model
model = keras.models.load_model("digit_model.keras")

# 2. Evaluate on MNIST test set
(_, _), (x_test, y_test) = keras.datasets.mnist.load_data()
x_test_norm = (x_test.astype("float32") / 255.0)[..., np.newaxis]

loss, acc = model.evaluate(x_test_norm, y_test, verbose=0)
print(f"Loaded model test accuracy: {acc:.4f}")

# 3. Predict on first 10 test images
probs = model.predict(x_test_norm[:10], verbose=0)
for idx in range(10):
    pred = int(np.argmax(probs[idx]))
    conf = float(np.max(probs[idx]))
    print(f"Sample {idx}: predicted={pred} ({conf:.2%}), actual={int(y_test[idx])}")


# 4. Optional: predict from a custom image file
def predict_digit_image(image_path: str, invert_colors: bool = False) -> tuple[int, float]:
    img = Image.open(image_path).convert("L").resize((28, 28))
    arr = np.asarray(img, dtype="float32")
    if invert_colors:
        arr = 255.0 - arr
    arr = (arr / 255.0)[np.newaxis, ..., np.newaxis]
    pred_probs = model.predict(arr, verbose=0)[0]
    return int(np.argmax(pred_probs)), float(np.max(pred_probs))


# Example:
# digit, confidence = predict_digit_image("digit.png", invert_colors=True)
# print(f"Custom image -> digit: {digit}, confidence: {confidence:.2%}")
```
