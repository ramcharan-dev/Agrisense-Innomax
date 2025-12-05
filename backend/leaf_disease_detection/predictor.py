import numpy as np
import cv2
import os
import json
import argparse
from PIL import Image
import matplotlib.pyplot as plt

from model import LeafDiseaseCNN, get_class_names, get_class_index
from data_preprocessing import DataPreprocessor

class DiseasePredictor:
    """
    Leaf disease prediction interface
    """
    
    def __init__(self, model_path=None, model=None):
        """
        Initialize the predictor
        
        Args:
            model_path: Path to trained model weights
            model: Pre-loaded LeafDiseaseCNN model
        """
        self.class_names = get_class_names()
        self.preprocessor = DataPreprocessor()
        
        if model is not None:
            self.model = model
        elif model_path is not None:
            self.model = LeafDiseaseCNN(num_classes=len(self.class_names))
            self.model.load_weights(model_path)
        else:
            raise ValueError("Either model_path or model must be provided")
    
    def predict_image(self, image_path, top_k=5):
        """
        Predict disease for a single image
        
        Args:
            image_path: Path to the image file
            top_k: Number of top predictions to return
            
        Returns:
            Dictionary with prediction results
        """
        # Preprocess image
        image = self.preprocessor.preprocess_single_image(image_path)
        
        # Make prediction
        predictions = self.model.predict(image)
        predictions = predictions[0]  # Remove batch dimension
        
        # Get top-k predictions
        top_indices = np.argsort(predictions)[::-1][:top_k]
        top_predictions = [(self.class_names[i], float(predictions[i])) 
                          for i in top_indices]
        
        # Get overall prediction (highest probability)
        predicted_class = self.class_names[np.argmax(predictions)]
        confidence = float(np.max(predictions))
        
        return {
            'predicted_class': predicted_class,
            'confidence': confidence,
            'top_predictions': top_predictions,
            'all_probabilities': {self.class_names[i]: float(predictions[i]) 
                                for i in range(len(self.class_names))}
        }
    
    def predict_batch(self, image_paths, top_k=5):
        """
        Predict diseases for multiple images
        
        Args:
            image_paths: List of image file paths
            top_k: Number of top predictions to return
            
        Returns:
            List of prediction results
        """
        results = []
        
        for image_path in image_paths:
            try:
                result = self.predict_image(image_path, top_k)
                result['image_path'] = image_path
                result['status'] = 'success'
            except Exception as e:
                result = {
                    'image_path': image_path,
                    'status': 'error',
                    'error': str(e)
                }
            results.append(result)
        
        return results
    
    def predict_directory(self, directory_path, top_k=5, output_file=None):
        """
        Predict diseases for all images in a directory
        
        Args:
            directory_path: Path to directory containing images
            top_k: Number of top predictions to return
            output_file: Optional file to save results
            
        Returns:
            Dictionary with prediction results
        """
        # Get all image files
        image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
        image_files = []
        
        for root, dirs, files in os.walk(directory_path):
            for file in files:
                if file.lower().endswith(image_extensions):
                    image_files.append(os.path.join(root, file))
        
        print(f"Found {len(image_files)} images in {directory_path}")
        
        # Predict for all images
        results = self.predict_batch(image_files, top_k)
        
        # Calculate statistics
        successful_predictions = [r for r in results if r['status'] == 'success']
        failed_predictions = [r for r in results if r['status'] == 'error']
        
        # Class distribution
        class_counts = {}
        for result in successful_predictions:
            predicted_class = result['predicted_class']
            class_counts[predicted_class] = class_counts.get(predicted_class, 0) + 1
        
        summary = {
            'total_images': len(image_files),
            'successful_predictions': len(successful_predictions),
            'failed_predictions': len(failed_predictions),
            'class_distribution': class_counts,
            'results': results
        }
        
        # Save results if output file specified
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(summary, f, indent=2)
            print(f"Results saved to {output_file}")
        
        return summary
    
    def visualize_prediction(self, image_path, save_path=None, show_plot=True):
        """
        Visualize prediction with image and confidence scores
        
        Args:
            image_path: Path to the image file
            save_path: Path to save the visualization
            show_plot: Whether to display the plot
        """
        # Make prediction
        result = self.predict_image(image_path, top_k=10)
        
        # Load original image
        image = cv2.imread(image_path)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Create visualization
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Display image
        ax1.imshow(image)
        ax1.set_title(f'Predicted: {result["predicted_class"]}\nConfidence: {result["confidence"]:.3f}')
        ax1.axis('off')
        
        # Display top predictions
        top_predictions = result['top_predictions'][:10]
        classes = [pred[0] for pred in top_predictions]
        confidences = [pred[1] for pred in top_predictions]
        
        bars = ax2.barh(range(len(classes)), confidences)
        ax2.set_yticks(range(len(classes)))
        ax2.set_yticklabels([cls.replace('_', ' ').title() for cls in classes])
        ax2.set_xlabel('Confidence')
        ax2.set_title('Top Predictions')
        ax2.set_xlim(0, 1)
        
        # Color bars based on confidence
        for bar, conf in zip(bars, confidences):
            if conf > 0.8:
                bar.set_color('green')
            elif conf > 0.5:
                bar.set_color('orange')
            else:
                bar.set_color('red')
        
        # Add confidence values on bars
        for i, (bar, conf) in enumerate(zip(bars, confidences)):
            ax2.text(conf + 0.01, bar.get_y() + bar.get_height()/2, 
                    f'{conf:.3f}', va='center', fontsize=8)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Visualization saved to {save_path}")
        
        if show_plot:
            plt.show()
        else:
            plt.close()
        
        return result
    
    def get_disease_info(self, disease_name):
        """
        Get information about a specific disease
        
        Args:
            disease_name: Name of the disease
            
        Returns:
            Dictionary with disease information
        """
        # This could be expanded with a database of disease information
        disease_info = {
            'name': disease_name,
            'category': self._get_disease_category(disease_name),
            'severity': self._get_disease_severity(disease_name),
            'treatment_recommendation': self._get_treatment_recommendation(disease_name)
        }
        
        return disease_info
    
    def _get_disease_category(self, disease_name):
        """Get disease category based on name"""
        if 'healthy' in disease_name.lower():
            return 'Healthy'
        elif 'background' in disease_name.lower():
            return 'Background'
        elif any(word in disease_name.lower() for word in ['scab', 'rot', 'rust', 'spot', 'blight']):
            return 'Fungal Disease'
        elif any(word in disease_name.lower() for word in ['bacterial']):
            return 'Bacterial Disease'
        elif any(word in disease_name.lower() for word in ['virus', 'mosaic', 'curl']):
            return 'Viral Disease'
        elif 'mildew' in disease_name.lower():
            return 'Fungal Disease'
        else:
            return 'Unknown'
    
    def _get_disease_severity(self, disease_name):
        """Get disease severity level"""
        if 'healthy' in disease_name.lower():
            return 'None'
        elif any(word in disease_name.lower() for word in ['late_blight', 'bacterial_spot', 'virus']):
            return 'High'
        elif any(word in disease_name.lower() for word in ['early_blight', 'rot', 'rust']):
            return 'Medium'
        else:
            return 'Low'
    
    def _get_treatment_recommendation(self, disease_name):
        """Get basic treatment recommendation"""
        if 'healthy' in disease_name.lower():
            return 'No treatment needed. Continue good agricultural practices.'
        elif 'background' in disease_name.lower():
            return 'No leaf detected. Ensure proper image capture.'
        elif 'fungal' in self._get_disease_category(disease_name).lower():
            return 'Apply appropriate fungicide. Improve air circulation and avoid overhead watering.'
        elif 'bacterial' in self._get_disease_category(disease_name).lower():
            return 'Apply copper-based bactericides. Remove infected plant parts.'
        elif 'viral' in self._get_disease_category(disease_name).lower():
            return 'Remove infected plants. Control insect vectors. Use resistant varieties.'
        else:
            return 'Consult agricultural extension service for specific treatment recommendations.'


def main():
    parser = argparse.ArgumentParser(description='Leaf Disease Prediction')
    parser.add_argument('--model_path', type=str, required=True,
                        help='Path to trained model weights')
    parser.add_argument('--input', type=str, required=True,
                        help='Input image file or directory')
    parser.add_argument('--output', type=str, default=None,
                        help='Output file for results (JSON format)')
    parser.add_argument('--top_k', type=int, default=5,
                        help='Number of top predictions to show')
    parser.add_argument('--visualize', action='store_true',
                        help='Show visualization of predictions')
    parser.add_argument('--save_viz', type=str, default=None,
                        help='Path to save visualization')
    
    args = parser.parse_args()
    
    # Initialize predictor
    predictor = DiseasePredictor(model_path=args.model_path)
    
    if os.path.isfile(args.input):
        # Single image prediction
        print(f"Predicting disease for: {args.input}")
        result = predictor.predict_image(args.input, top_k=args.top_k)
        
        print("\nPrediction Results:")
        print("-" * 40)
        print(f"Predicted Class: {result['predicted_class']}")
        print(f"Confidence: {result['confidence']:.4f}")
        
        print(f"\nTop {args.top_k} Predictions:")
        for i, (class_name, confidence) in enumerate(result['top_predictions'], 1):
            print(f"{i}. {class_name}: {confidence:.4f}")
        
        # Get disease information
        disease_info = predictor.get_disease_info(result['predicted_class'])
        print(f"\nDisease Information:")
        print(f"Category: {disease_info['category']}")
        print(f"Severity: {disease_info['severity']}")
        print(f"Recommendation: {disease_info['treatment_recommendation']}")
        
        # Visualize if requested
        if args.visualize or args.save_viz:
            predictor.visualize_prediction(args.input, args.save_viz, args.visualize)
        
        # Save results if specified
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\nResults saved to {args.output}")
    
    elif os.path.isdir(args.input):
        # Directory prediction
        print(f"Predicting diseases for images in: {args.input}")
        summary = predictor.predict_directory(args.input, args.top_k, args.output)
        
        print(f"\nPrediction Summary:")
        print("-" * 40)
        print(f"Total images: {summary['total_images']}")
        print(f"Successful predictions: {summary['successful_predictions']}")
        print(f"Failed predictions: {summary['failed_predictions']}")
        
        print(f"\nClass Distribution:")
        for class_name, count in summary['class_distribution'].items():
            print(f"{class_name}: {count}")
    
    else:
        print(f"Error: {args.input} is not a valid file or directory")

if __name__ == '__main__':
    main()
