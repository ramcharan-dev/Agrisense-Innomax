#!/usr/bin/env python3
"""
Training script for the 9-layer CNN leaf disease detection model
"""

import os
import argparse
import json
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

from model import LeafDiseaseCNN, get_class_names
from data_preprocessing import DataPreprocessor, get_data_info

def plot_training_history(history, save_path='training_history.png'):
    """
    Plot training history curves
    
    Args:
        history: Training history object
        save_path: Path to save the plot
    """
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    
    # Accuracy plot
    ax1.plot(history.history['accuracy'], label='Training Accuracy')
    ax1.plot(history.history['val_accuracy'], label='Validation Accuracy')
    ax1.set_title('Model Accuracy')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Accuracy')
    ax1.legend()
    ax1.grid(True)
    
    # Loss plot
    ax2.plot(history.history['loss'], label='Training Loss')
    ax2.plot(history.history['val_loss'], label='Validation Loss')
    ax2.set_title('Model Loss')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Loss')
    ax2.legend()
    ax2.grid(True)
    
    # Top-5 Accuracy plot
    ax3.plot(history.history['top_5_accuracy'], label='Training Top-5 Accuracy')
    ax3.plot(history.history['val_top_5_accuracy'], label='Validation Top-5 Accuracy')
    ax3.set_title('Model Top-5 Accuracy')
    ax3.set_xlabel('Epoch')
    ax3.set_ylabel('Top-5 Accuracy')
    ax3.legend()
    ax3.grid(True)
    
    # Learning Rate plot (if available)
    if 'lr' in history.history:
        ax4.plot(history.history['lr'], label='Learning Rate')
        ax4.set_title('Learning Rate Schedule')
        ax4.set_xlabel('Epoch')
        ax4.set_ylabel('Learning Rate')
        ax4.legend()
        ax4.grid(True)
        ax4.set_yscale('log')
    else:
        ax4.text(0.5, 0.5, 'Learning Rate\nNot Available', 
                ha='center', va='center', transform=ax4.transAxes)
        ax4.set_title('Learning Rate Schedule')
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Training history plot saved to {save_path}")

def save_training_config(config, save_path='training_config.json'):
    """
    Save training configuration to JSON file
    
    Args:
        config: Configuration dictionary
        save_path: Path to save the configuration
    """
    with open(save_path, 'w') as f:
        json.dump(config, f, indent=2)
    print(f"Training configuration saved to {save_path}")

def evaluate_model(model, test_generator, class_names):
    """
    Evaluate model performance and print detailed metrics
    
    Args:
        model: Trained model
        test_generator: Test data generator
        class_names: List of class names
    """
    print("\n" + "="*50)
    print("MODEL EVALUATION")
    print("="*50)
    
    # Get evaluation metrics
    metrics = model.evaluate(test_generator)
    metric_dict = dict(zip(model.model.metrics_names, metrics))
    
    print(f"Test Loss: {metric_dict['loss']:.4f}")
    print(f"Test Accuracy: {metric_dict['accuracy']:.4f}")
    print(f"Test Top-5 Accuracy: {metric_dict['top_5_accuracy']:.4f}")
    
    # Get predictions for confusion matrix
    predictions = model.model.predict(test_generator)
    predicted_classes = np.argmax(predictions, axis=1)
    true_classes = test_generator.classes
    
    # Calculate per-class accuracy
    from sklearn.metrics import classification_report, confusion_matrix
    class_report = classification_report(
        true_classes, predicted_classes, 
        target_names=class_names,
        output_dict=True
    )
    
    print("\nPer-Class Performance:")
    print("-" * 50)
    for class_name in class_names:
        if class_name in class_report:
            precision = class_report[class_name]['precision']
            recall = class_report[class_name]['recall']
            f1_score = class_report[class_name]['f1-score']
            support = class_report[class_name]['support']
            print(f"{class_name:25s}: P={precision:.3f}, R={recall:.3f}, F1={f1_score:.3f}, N={support}")
    
    return metric_dict, class_report

def main():
    parser = argparse.ArgumentParser(description='Train Leaf Disease Detection CNN')
    parser.add_argument('--data_dir', type=str, required=True,
                        help='Path to training data directory')
    parser.add_argument('--test_dir', type=str, default=None,
                        help='Path to test data directory (optional)')
    parser.add_argument('--output_dir', type=str, default='./output',
                        help='Directory to save model and results')
    parser.add_argument('--epochs', type=int, default=50,
                        help='Number of training epochs')
    parser.add_argument('--batch_size', type=int, default=32,
                        help='Batch size for training')
    parser.add_argument('--img_size', type=int, default=256,
                        help='Input image size')
    parser.add_argument('--validation_split', type=float, default=0.2,
                        help='Validation split fraction')
    parser.add_argument('--learning_rate', type=float, default=0.001,
                        help='Initial learning rate')
    parser.add_argument('--resume', type=str, default=None,
                        help='Path to weights file to resume training')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Save training configuration
    config = {
        'data_dir': args.data_dir,
        'test_dir': args.test_dir,
        'output_dir': args.output_dir,
        'epochs': args.epochs,
        'batch_size': args.batch_size,
        'img_size': args.img_size,
        'validation_split': args.validation_split,
        'learning_rate': args.learning_rate,
        'resume': args.resume,
        'timestamp': datetime.now().isoformat()
    }
    save_training_config(config, os.path.join(args.output_dir, 'training_config.json'))
    
    print("="*60)
    print("LEAF DISEASE DETECTION CNN TRAINING")
    print("="*60)
    print(f"Configuration: {json.dumps(config, indent=2)}")
    
    # Get dataset information
    print("\nDataset Information:")
    print("-" * 30)
    data_info = get_data_info(args.data_dir)
    print(f"Total images: {data_info['total_images']}")
    print(f"Number of classes: {data_info['num_classes']}")
    print(f"Average images per class: {data_info['avg_images_per_class']:.1f}")
    
    # Initialize data preprocessor
    print("\nInitializing data preprocessor...")
    preprocessor = DataPreprocessor(
        target_size=(args.img_size, args.img_size),
        batch_size=args.batch_size
    )
    
    # Create data generators
    print("Creating data generators...")
    train_generator, val_generator = preprocessor.create_train_generator(
        args.data_dir, 
        validation_split=args.validation_split
    )
    
    test_generator = None
    if args.test_dir:
        print("Creating test generator...")
        test_generator = preprocessor.create_test_generator(args.test_dir)
    
    print(f"Training samples: {train_generator.samples}")
    print(f"Validation samples: {val_generator.samples}")
    if test_generator:
        print(f"Test samples: {test_generator.samples}")
    
    # Initialize model
    print("\nInitializing CNN model...")
    model = LeafDiseaseCNN(
        input_shape=(args.img_size, args.img_size, 3),
        num_classes=len(get_class_names())
    )
    
    # Print model summary
    print("\nModel Architecture:")
    print("-" * 30)
    model.get_model_summary()
    
    # Load pre-trained weights if specified
    if args.resume:
        print(f"\nLoading weights from {args.resume}...")
        model.load_weights(args.resume)
    
    # Train the model
    print(f"\nStarting training for {args.epochs} epochs...")
    print("-" * 50)
    
    model_path = os.path.join(args.output_dir, 'best_model.h5')
    history = model.train(
        train_generator=train_generator,
        val_generator=val_generator,
        epochs=args.epochs,
        model_path=model_path
    )
    
    # Plot training history
    print("\nPlotting training history...")
    plot_save_path = os.path.join(args.output_dir, 'training_history.png')
    plot_training_history(history, plot_save_path)
    
    # Evaluate on test set if available
    if test_generator:
        print("\nEvaluating on test set...")
        test_metrics, class_report = evaluate_model(model, test_generator, get_class_names())
        
        # Save evaluation results
        eval_results = {
            'test_metrics': test_metrics,
            'class_report': class_report
        }
        with open(os.path.join(args.output_dir, 'evaluation_results.json'), 'w') as f:
            json.dump(eval_results, f, indent=2)
    
    # Save final model
    final_model_path = os.path.join(args.output_dir, 'final_model.h5')
    model.model.save(final_model_path)
    print(f"\nFinal model saved to {final_model_path}")
    
    print("\n" + "="*60)
    print("TRAINING COMPLETED SUCCESSFULLY!")
    print("="*60)
    print(f"Results saved in: {args.output_dir}")
    print(f"Best model: {model_path}")
    print(f"Final model: {final_model_path}")
    print(f"Training history plot: {plot_save_path}")

if __name__ == '__main__':
    main()
