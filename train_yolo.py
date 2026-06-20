import os
from ultralytics import YOLO

def main():
    # Define paths
    dataset_yaml = "C:/Users/WINDOWS/OneDrive/Desktop/sortex/data_template.yaml"
    
    if not os.path.exists(dataset_yaml):
        print(f"Error: Dataset configuration not found at {dataset_yaml}")
        return

    print("--- Tomato Quality Sorting System Model Training ---")
    print("Loading pretrained YOLOv11 model (yolo11n.pt)...")
    
    # Initialize YOLOv11 model (detection)
    model = YOLO("yolo11n.pt") 

    print("\nStarting Custom Training...")
    print("NOTE: Make sure your annotated dataset is located under C:/Users/WINDOWS/OneDrive/Desktop/sortex/dataset/")
    print("Press Ctrl+C to abort training.")

    # Train the model
    # It will automatically detect if CUDA/GPU is available and use it, otherwise falls back to CPU.
    results = model.train(
        data=dataset_yaml,
        epochs=100,
        imgsz=640,
        batch=16,
        device=0,  # Change to device="cpu" if you do not have an NVIDIA GPU with CUDA
        project="C:/Users/WINDOWS/OneDrive/Desktop/sortex/runs",
        name="tomato_sorting",
        workers=4,
        plots=True
    )
    
    print("\nTraining complete!")
    print("Best model weights saved at: C:/Users/WINDOWS/OneDrive/Desktop/sortex/runs/tomato_sorting/weights/best.pt")

if __name__ == "__main__":
    main()
