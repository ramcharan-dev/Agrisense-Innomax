# Leaf Disease Detection System

## Overview
This system implements a 9-layer Deep Convolutional Neural Network for identifying plant leaf diseases across 39 different classes.

## Dataset
- **Source**: Mendeley Data - Identification of Plant Leaf Diseases Using a 9-layer Deep CNN
- **Classes**: 39 different plant leaf disease and healthy classes
- **Total Images**: 61,486 images
- **Augmentation**: Image flipping, Gamma correction, noise injection, PCA color augmentation, rotation, and scaling

## Classes
1. Apple_scab
2. Apple_black_rot
3. Apple_cedar_apple_rust
4. Apple_healthy
5. Background_without_leaves
6. Blueberry_healthy
7. Cherry_powdery_mildew
8. Cherry_healthy
9. Corn_gray_leaf_spot
10. Corn_common_rust
11. Corn_northern_leaf_blight
12. Corn_healthy
13. Grape_black_rot
14. Grape_black_measles
15. Grape_leaf_blight
16. Grape_healthy
17. Orange_haunglongbing
18. Peach_bacterial_spot
19. Peach_healthy
20. Pepper_bacterial_spot
21. Pepper_healthy
22. Potato_early_blight
23. Potato_healthy
24. Potato_late_blight
25. Raspberry_healthy
26. Soybean_healthy
27. Squash_powdery_mildew
28. Strawberry_healthy
29. Strawberry_leaf_scorch
30. Tomato_bacterial_spot
31. Tomato_early_blight
32. Tomato_healthy
33. Tomato_late_blight
34. Tomato_leaf_mold
35. Tomato_septoria_leaf_spot
36. Tomato_spider_mites_two-spotted_spider_mite
37. Tomato_target_spot
38. Tomato_mosaic_virus
39. Tomato_yellow_leaf_curl_virus

## Architecture
9-layer CNN architecture as described in the research paper.

## Usage
```python
from leaf_disease_detection.model import LeafDiseaseCNN
from leaf_disease_detection.predictor import DiseasePredictor

# Initialize model
model = LeafDiseaseCNN(num_classes=39)

# Load trained weights
model.load_weights('path/to/weights.h5')

# Make predictions
predictor = DiseasePredictor(model)
result = predictor.predict_image('path/to/leaf_image.jpg')
```
