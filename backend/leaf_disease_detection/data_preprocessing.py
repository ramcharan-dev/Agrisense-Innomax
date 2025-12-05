import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import numpy as np
import cv2
import os
from sklearn.model_selection import train_test_split
import shutil

class DataPreprocessor:
    """
    Data preprocessing and augmentation for leaf disease detection
    Implements the 6 augmentation techniques used in the original paper:
    1. Image flipping
    2. Gamma correction
    3. Noise injection
    4. PCA color augmentation
    5. Rotation
    6. Scaling
    """
    
    def __init__(self, target_size=(256, 256), batch_size=32):
        """
        Initialize the data preprocessor
        
        Args:
            target_size: Target image size (height, width)
            batch_size: Batch size for data generators
        """
        self.target_size = target_size
        self.batch_size = batch_size
        self.class_labels = [
            'Apple_scab', 'Apple_black_rot', 'Apple_cedar_apple_rust', 'Apple_healthy',
            'Background_without_leaves', 'Blueberry_healthy', 'Cherry_powdery_mildew',
            'Cherry_healthy', 'Corn_gray_leaf_spot', 'Corn_common_rust',
            'Corn_northern_leaf_blight', 'Corn_healthy', 'Grape_black_rot',
            'Grape_black_measles', 'Grape_leaf_blight', 'Grape_healthy',
            'Orange_haunglongbing', 'Peach_bacterial_spot', 'Peach_healthy',
            'Pepper_bacterial_spot', 'Pepper_healthy', 'Potato_early_blight',
            'Potato_healthy', 'Potato_late_blight', 'Raspberry_healthy',
            'Soybean_healthy', 'Squash_powdery_mildew', 'Strawberry_healthy',
            'Strawberry_leaf_scorch', 'Tomato_bacterial_spot', 'Tomato_early_blight',
            'Tomato_healthy', 'Tomato_late_blight', 'Tomato_leaf_mold',
            'Tomato_septoria_leaf_spot', 'Tomato_spider_mites_two-spotted_spider_mite',
            'Tomato_target_spot', 'Tomato_mosaic_virus', 'Tomato_yellow_leaf_curl_virus'
        ]
    
    def create_train_generator(self, data_dir, validation_split=0.2):
        """
        Create training data generator with augmentation
        
        Args:
            data_dir: Directory containing training data
            validation_split: Fraction of data to use for validation
            
        Returns:
            Training and validation data generators
        """
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=40,  # Rotation augmentation
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,  # Scaling augmentation
            horizontal_flip=True,  # Image flipping
            vertical_flip=True,
            fill_mode='nearest',
            validation_split=validation_split,
            brightness_range=[0.8, 1.2],  # Gamma correction approximation
            channel_shift_range=20  # Color variation
        )
        
        train_generator = train_datagen.flow_from_directory(
            data_dir,
            target_size=self.target_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='training',
            shuffle=True,
            seed=42
        )
        
        val_generator = train_datagen.flow_from_directory(
            data_dir,
            target_size=self.target_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='validation',
            shuffle=False,
            seed=42
        )
        
        return train_generator, val_generator
    
    def create_test_generator(self, data_dir):
        """
        Create test data generator (no augmentation)
        
        Args:
            data_dir: Directory containing test data
            
        Returns:
            Test data generator
        """
        test_datagen = ImageDataGenerator(rescale=1./255)
        
        test_generator = test_datagen.flow_from_directory(
            data_dir,
            target_size=self.target_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            shuffle=False
        )
        
        return test_generator
    
    def gamma_correction(self, image, gamma=1.0):
        """
        Apply gamma correction to an image
        
        Args:
            image: Input image array
            gamma: Gamma value (1.0 = no change, <1.0 = brighter, >1.0 = darker)
            
        Returns:
            Gamma corrected image
        """
        # Build a lookup table mapping the pixel values [0, 255] to their adjusted gamma values
        inv_gamma = 1.0 / gamma
        table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
        
        # Apply gamma correction using the lookup table
        return cv2.LUT(image, table)
    
    def add_noise(self, image, noise_type='gaussian', mean=0, std=0.01):
        """
        Add noise to an image
        
        Args:
            image: Input image array
            noise_type: Type of noise ('gaussian' or 'salt_pepper')
            mean: Mean for Gaussian noise
            std: Standard deviation for Gaussian noise
            
        Returns:
            Noisy image
        """
        if noise_type == 'gaussian':
            row, col, ch = image.shape
            gauss = np.random.normal(mean, std, (row, col, ch))
            noisy = image + gauss * 255
            noisy = np.clip(noisy, 0, 255)
            return noisy.astype(np.uint8)
        
        elif noise_type == 'salt_pepper':
            row, col = image.shape[:2]
            s_vs_p = 0.5
            amount = 0.004
            noisy = np.copy(image)
            
            # Salt mode
            num_salt = np.ceil(amount * image.size * s_vs_p)
            coords = [np.random.randint(0, i - 1, int(num_salt)) for i in image.shape]
            noisy[coords] = 255
            
            # Pepper mode
            num_pepper = np.ceil(amount * image.size * (1. - s_vs_p))
            coords = [np.random.randint(0, i - 1, int(num_pepper)) for i in image.shape]
            noisy[coords] = 0
            
            return noisy
    
    def pca_color_augmentation(self, image):
        """
        Apply PCA color augmentation to an image
        
        Args:
            image: Input image array
            
        Returns:
            PCA augmented image
        """
        img = image.reshape((-1, 3))
        img = img.astype(np.float32)
        
        # Calculate PCA
        mean = np.mean(img, axis=0)
        img_centered = img - mean
        cov = np.cov(img_centered, rowvar=False)
        eig_vals, eig_vecs = np.linalg.eigh(cov)
        
        # Create random perturbation
        alpha = np.random.normal(0, 0.1, 3)
        perturbation = eig_vecs @ (alpha * eig_vals)
        
        # Apply perturbation
        img_pca = img_centered + perturbation
        img_pca = img_pca + mean
        img_pca = np.clip(img_pca, 0, 255)
        
        return img_pca.reshape(image.shape).astype(np.uint8)
    
    def preprocess_single_image(self, image_path):
        """
        Preprocess a single image for prediction
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Preprocessed image array
        """
        # Load and resize image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image from {image_path}")
        
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image = cv2.resize(image, self.target_size)
        
        # Normalize pixel values
        image = image.astype(np.float32) / 255.0
        
        return image
    
    def augment_image(self, image, apply_all=False):
        """
        Apply augmentation techniques to an image
        
        Args:
            image: Input image array
            apply_all: If True, apply all augmentations, if False, apply random ones
            
        Returns:
            Augmented image
        """
        if apply_all:
            # Apply all augmentations sequentially
            augmented = self.gamma_correction(image, gamma=np.random.uniform(0.8, 1.2))
            augmented = self.add_noise(augmented, noise_type='gaussian')
            augmented = self.pca_color_augmentation(augmented)
            
            # Random rotation
            angle = np.random.uniform(-30, 30)
            h, w = augmented.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            augmented = cv2.warpAffine(augmented, M, (w, h))
            
            # Random scaling
            scale = np.random.uniform(0.8, 1.2)
            M = cv2.getRotationMatrix2D(center, 0, scale)
            augmented = cv2.warpAffine(augmented, M, (w, h))
            
            # Random flip
            if np.random.random() > 0.5:
                augmented = cv2.flip(augmented, 1)  # Horizontal flip
            if np.random.random() > 0.5:
                augmented = cv2.flip(augmented, 0)  # Vertical flip
                
        else:
            # Apply random subset of augmentations
            augmented = image.copy()
            
            if np.random.random() > 0.5:
                augmented = self.gamma_correction(augmented, gamma=np.random.uniform(0.8, 1.2))
            
            if np.random.random() > 0.5:
                augmented = self.add_noise(augmented, noise_type='gaussian')
            
            if np.random.random() > 0.5:
                augmented = self.pca_color_augmentation(augmented)
            
            if np.random.random() > 0.5:
                angle = np.random.uniform(-30, 30)
                h, w = augmented.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, angle, 1.0)
                augmented = cv2.warpAffine(augmented, M, (w, h))
            
            if np.random.random() > 0.5:
                scale = np.random.uniform(0.8, 1.2)
                h, w = augmented.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, 0, scale)
                augmented = cv2.warpAffine(augmented, M, (w, h))
            
            if np.random.random() > 0.5:
                augmented = cv2.flip(augmented, 1)  # Horizontal flip
        
        return augmented
    
    def create_balanced_dataset(self, source_dir, target_dir, samples_per_class=1000):
        """
        Create a balanced dataset by sampling and augmenting images
        
        Args:
            source_dir: Source directory with original data
            target_dir: Target directory for balanced dataset
            samples_per_class: Target number of samples per class
        """
        if os.path.exists(target_dir):
            shutil.rmtree(target_dir)
        os.makedirs(target_dir)
        
        for class_name in self.class_labels:
            class_source_dir = os.path.join(source_dir, class_name)
            class_target_dir = os.path.join(target_dir, class_name)
            os.makedirs(class_target_dir, exist_ok=True)
            
            if not os.path.exists(class_source_dir):
                print(f"Warning: Class directory {class_source_dir} not found")
                continue
            
            # Get list of images
            images = [f for f in os.listdir(class_source_dir) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            
            print(f"Processing class {class_name}: {len(images)} original images")
            
            # Copy original images
            for i, img_name in enumerate(images[:samples_per_class]):
                src_path = os.path.join(class_source_dir, img_name)
                dst_path = os.path.join(class_target_dir, f"original_{i:04d}_{img_name}")
                shutil.copy2(src_path, dst_path)
            
            # Generate augmented images if needed
            current_count = len(images)
            while current_count < samples_per_class:
                # Select random original image
                img_name = np.random.choice(images)
                img_path = os.path.join(class_source_dir, img_name)
                
                # Load and augment
                image = cv2.imread(img_path)
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                augmented = self.augment_image(image, apply_all=False)
                
                # Save augmented image
                aug_name = f"augmented_{current_count:04d}_{img_name}"
                aug_path = os.path.join(class_target_dir, aug_name)
                aug_bgr = cv2.cvtColor(augmented, cv2.COLOR_RGB2BGR)
                cv2.imwrite(aug_path, aug_bgr)
                
                current_count += 1
            
            print(f"Created {samples_per_class} samples for class {class_name}")


def get_data_info(data_dir):
    """
    Get information about the dataset
    
    Args:
        data_dir: Directory containing the dataset
        
    Returns:
        Dictionary with dataset information
    """
    class_counts = {}
    total_images = 0
    
    for class_name in os.listdir(data_dir):
        class_dir = os.path.join(data_dir, class_name)
        if os.path.isdir(class_dir):
            images = [f for f in os.listdir(class_dir) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            class_counts[class_name] = len(images)
            total_images += len(images)
    
    return {
        'total_images': total_images,
        'num_classes': len(class_counts),
        'class_counts': class_counts,
        'avg_images_per_class': total_images / len(class_counts) if class_counts else 0
    }
