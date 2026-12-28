import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras import layers, models
from tensorflow.keras.callbacks import EarlyStopping

# 📁 Paths
train_dir = "dataset/train"
val_dir = "dataset/valid"
test_dir = "dataset/test"

# 🔥 STRONG AUGMENTATION (for real-world)
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=40,
    zoom_range=0.4,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    horizontal_flip=True,
    brightness_range=[0.6, 1.4],
    fill_mode='nearest'
)

val_datagen = ImageDataGenerator(rescale=1./255)
test_datagen = ImageDataGenerator(rescale=1./255)

# 📊 Data loaders
train_data = train_datagen.flow_from_directory(
    train_dir,
    target_size=(224,224),
    batch_size=32,
    class_mode='categorical'
)

val_data = val_datagen.flow_from_directory(
    val_dir,
    target_size=(224,224),
    batch_size=32,
    class_mode='categorical'
)

test_data = test_datagen.flow_from_directory(
    test_dir,
    target_size=(224,224),
    batch_size=32,
    class_mode='categorical'
)

# 🔥 IMPORTANT: Save class labels
print("\nCLASS INDICES:", train_data.class_indices)

# 🔥 Pretrained Model
base_model = MobileNetV2(
    input_shape=(224,224,3),
    include_top=False,
    weights='imagenet'
)

# ❌ Freeze base model initially
base_model.trainable = False

# 🔥 Custom Head
x = base_model.output
x = layers.GlobalAveragePooling2D()(x)
x = layers.BatchNormalization()(x)
x = layers.Dense(128, activation='relu')(x)
x = layers.Dropout(0.5)(x)

output = layers.Dense(train_data.num_classes, activation='softmax')(x)

model = models.Model(inputs=base_model.input, outputs=output)

# 🔥 Compile (Phase 1)
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# 🔥 Early stopping
early_stop = EarlyStopping(
    monitor='val_loss',
    patience=3,
    restore_best_weights=True
)

# 🚀 TRAIN PHASE 1
model.fit(
    train_data,
    validation_data=val_data,
    epochs=7,
    callbacks=[early_stop]
)

# 🔥 Fine-tuning
base_model.trainable = True

# Freeze most layers, train last layers
for layer in base_model.layers[:-30]:
    layer.trainable = False

# 🔥 Recompile (low learning rate)
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.00001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# 🚀 TRAIN PHASE 2
model.fit(
    train_data,
    validation_data=val_data,
    epochs=7,
    callbacks=[early_stop]
)

# 🔥 Evaluate
loss, acc = model.evaluate(test_data)
print("\n✅ Test Accuracy:", acc)

# 🔥 Save model (NEW FORMAT)
model.save("model.keras")

print("\n🎉 Model trained successfully!")