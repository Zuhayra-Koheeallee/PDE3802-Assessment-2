# PDE3802 – Artificial Intelligence (AI) in Robotics
## Assessment 2 – Object Detection and 3D Pose Estimation

## 1. Project Overview

This project implements a computer vision system using a Raspberry Pi to detect five physical objects and estimate their 3D positions and orientations.

The system uses ArUco markers for two objects and a trained YOLO keypoint detection model for three objects without markers.

The estimated object poses are published through ROS2 TF frames and visualised in RViz.

## 2. Group Members

- Zuhayra Koheeallee
- Ayush Joyram

## 3. Selected Objects

| Object | Detection Method | TF Frame |
|---|---|---|
| Air purifier box | ArUco marker ID 0 | tagged_air_purifier_box |
| Camera box | ArUco marker ID 1 | tagged_camera_box |
| Calculator | YOLO keypoint detection | calculator |
| Stapler | YOLO keypoint detection | stapler |
| Tea box | YOLO keypoint detection | tea_box |

## 4. System Architecture

The system follows the following processing stages:

1. Capture live images using the camera.
2. Detect ArUco markers using OpenCV.
3. Detect untagged objects and their keypoints using YOLO.
4. Estimate the 3D position and orientation using Perspective-n-Point (PnP).
5. Apply pose smoothing to reduce fluctuations.
6. Publish the estimated poses as ROS2 TF transforms.
7. Display the camera images and object frames in RViz.

Each object has its own unique TF frame relative to the camera optical frame.

## 5. Hardware and Software

### Hardware

- Raspberry Pi 4 Model B
- USB camera
- Monitor
- Keyboard and mouse
- MacBook for remote development
- Printed ArUco markers
- Printed chessboard for camera calibration

### Software

- Raspberry Pi OS
- Docker
- ROS2 Jazzy
- Python
- OpenCV 4.11
- NumPy 1.26
- Ultralytics YOLO11n-pose
- NCNN
- Roboflow
- Google Colab
- RViz
- Visual Studio Code
- Git and GitHub

## 6. Repository Structure

    PDE3802-Assessment-2/
    ├── config/
    │   ├── calib.npz
    │   └── objects.yaml
    ├── docker/
    │   ├── Dockerfile
    │   └── compose.yaml
    ├── launch/
    │   └── pose_demo.launch.py
    ├── models/
    │   ├── best.pt
    │   └── best_ncnn_model/
    ├── pde3802_pose/
    │   ├── __init__.py
    │   ├── object_pose_node.py
    │   └── pose_utils.py
    ├── resource/
    ├── rviz/
    │   └── pose_demo.rviz
    ├── tools/
    │   ├── calibrate_camera.py
    │   ├── capture_images.py
    │   ├── kp_pnp_check.py
    │   └── test_camera.py
    ├── PDE3802_YOLO_Keypoint_Training_PI03.ipynb
    ├── package.xml
    ├── setup.cfg
    ├── setup.py
    └── README.md

## 7. Camera Calibration

Camera calibration was performed using 25 chessboard images.

| Parameter | Value |
|---|---|
| Image resolution | 640 x 480 |
| Chessboard inner corners | 9 x 6 |
| Square size | 0.024 m |
| RMS reprojection error | 0.381 pixels |
| fx | 909.36 |
| fy | 912.83 |
| cx | 262.97 |
| cy | 374.18 |

The camera matrix and distortion coefficients are stored in config/calib.npz.

These calibration parameters are used during pose estimation to account for camera characteristics and lens distortion.

## 8. ArUco Marker Detection

The two tagged objects use the DICT_5X5_100 ArUco dictionary.

| Object | Marker ID | Marker Size |
|---|---|---|
| Air purifier box | 0 | 0.048 m |
| Camera box | 1 | 0.038 m |

The detected marker corners, physical marker dimensions and camera calibration parameters are used to estimate the position and orientation of each tagged object.

## 9. YOLO Keypoint Detection

A custom YOLO11n-pose model was trained to detect three objects:

- Calculator
- Stapler
- Tea box

Each object has six defined keypoints.

The physical coordinates of these keypoints were measured and stored in config/objects.yaml.

The predicted 2D keypoints are matched with their corresponding 3D coordinates to estimate object poses using PnP.

### Dataset

The dataset was prepared and annotated using Roboflow.

| Dataset Split | Number of Images |
|---|---:|
| Training | 630 |
| Validation | 60 |
| Testing | 30 |
| Total | 720 |

The dataset includes images produced through training data augmentation.

### Model Training

The model was trained using Google Colab with a Tesla T4 GPU.

| Parameter | Value |
|---|---|
| Model | YOLO11n-pose |
| Maximum epochs | 150 |
| Image size | 416 x 416 |
| Batch size | 16 |
| Number of classes | 3 |
| Keypoints per object | 6 |

### Model Evaluation

| Metric | Validation | Testing |
|---|---:|---:|
| Bounding box precision | 97.5% | 99.3% |
| Bounding box recall | 98.2% | 100% |
| Bounding box mAP50 | 97.2% | 100% |
| Keypoint precision | 97.4% | 99.3% |
| Keypoint recall | 98.1% | 100% |
| Keypoint mAP50 | 97.3% | 100% |
| Keypoint mAP50-95 | 92.2% | 98.4% |

These results represent model performance on the validation and test datasets. They do not represent absolute 3D pose accuracy or guaranteed live detection performance.

The training, evaluation and export process is available in PDE3802_YOLO_Keypoint_Training_PI03.ipynb.

### Model Deployment

The trained PyTorch model, best.pt, was exported to NCNN format for deployment on the Raspberry Pi.

Both models are included in the repository.

The live system uses best_ncnn_model.

Retraining is not required to run the application.

## 10. Installation

### Prerequisites

- Raspberry Pi running Raspberry Pi OS
- Docker Engine and Docker Compose
- Git
- Connected USB camera
- Desktop environment for RViz

### Step 1: Clone the repository

Run on the Raspberry Pi host, outside Docker:

```bash
mkdir -p ~/ros2_ws/src

cd ~/ros2_ws/src

git clone https://github.com/Zuhayra-Koheeallee/PDE3802-Assessment-2.git pde3802_pose
```

If the package already exists in this location, do not clone over the existing installation.

### Step 2: Build the Docker image

Run on the Raspberry Pi host:

```bash
cd ~/ros2_ws/src/pde3802_pose/docker

docker compose build
docker compose up -d
```

The Docker image contains ROS2 Jazzy, RViz and the required computer vision libraries.

The Compose configuration is intended for a trusted local development environment because it uses privileged device access.

### Step 3: Configure display access

Run from the Raspberry Pi desktop terminal:

```bash
docker cp ~/.Xauthority ros_dev:/root/.Xauthority
```

Enter the Docker container:

```bash
docker exec -it -e DISPLAY=:0 -e XAUTHORITY=/root/.Xauthority ros_dev bash
```

### Step 4: Build the ROS2 package

Run inside the Docker container:

```bash
source /opt/ros/jazzy/setup.bash

cd /root/ros2_ws

colcon build --symlink-install --packages-select pde3802_pose

source install/setup.bash
```

## 11. Running the Application

Run inside the Docker container:

```bash
source /opt/ros/jazzy/setup.bash
source /root/ros2_ws/install/setup.bash

ros2 launch pde3802_pose pose_demo.launch.py
```

The launch file starts:

- The static camera transform.
- The object pose estimation node.
- RViz with the saved configuration.

To run the detection node without automatically launching RViz:

```bash
ros2 run pde3802_pose object_pose_node
```

To stop the application, press Ctrl+C.

## 12. Expected Outputs

The application displays:

- Live camera images.
- Detected ArUco markers.
- Predicted and numbered YOLO keypoints.
- Object names and estimated depth.
- Estimated object coordinate axes.
- Individual TF frames in RViz.
- Position and orientation information in the terminal.

The camera optical coordinate system uses:

- X: right
- Y: down
- Z: forward

All translation values are expressed in metres.

The camera image is published on:

    /object_pose/image

Object transforms are published on:

    /tf

### Example: View the calculator transform

Open another terminal inside the Docker container:

```bash
source /opt/ros/jazzy/setup.bash
source /root/ros2_ws/install/setup.bash

ros2 run tf2_ros tf2_echo camera_optical_frame calculator
```

The output displays the estimated translation and rotation of the calculator relative to the camera.

The values change when the object moves and its pose is successfully estimated.

## 13. System Testing

The following tests were performed:

| Test | Observed Result |
|---|---|
| Camera calibration | Completed |
| Air purifier box detection | Demonstrated |
| Camera box detection | Demonstrated |
| Calculator detection | Demonstrated |
| Stapler detection | Demonstrated with intermittent failures |
| Tea box detection | Demonstrated |
| 3D pose estimation | Demonstrated for all five objects |
| ROS2 TF integration | Successful |
| RViz visualisation | Successful |
| Object movement tracking | Tested |
| Multiple object detection | Demonstrated |
| Different backgrounds | Tested with occasional missed detections |
| Final system launch | Successful |

Screenshots and a final demonstration video were recorded as evidence of system testing.

## 14. Troubleshooting

### Camera not detected

Run on the Raspberry Pi host:

```bash
lsusb
ls -l /dev/video*
```

Check that the USB camera is connected and that /dev/video0 is available.

If the camera disconnects, stop the application, reconnect the camera and launch the application again.

### Docker container not running

Run on the Raspberry Pi host:

```bash
docker ps
```

If ros_dev exists but is stopped:

```bash
docker start ros_dev
```

### ROS2 package not found

Run inside Docker:

```bash
source /opt/ros/jazzy/setup.bash

cd /root/ros2_ws

colcon build --symlink-install --packages-select pde3802_pose

source install/setup.bash
```

### RViz does not open

Check that the Raspberry Pi desktop is running and that the DISPLAY and XAUTHORITY settings are correct.

Use the display access commands provided in the installation section.

### YOLO model not found

Check that the following directory exists inside Docker:

    /root/ros2_ws/src/pde3802_pose/models/best_ncnn_model

Check the model path in config/objects.yaml.

### Object detected but TF frame not displayed

Possible causes include:

- Low keypoint confidence.
- Incorrect keypoint predictions.
- Partial object occlusion.
- High reprojection error.
- Poor lighting conditions.

The system rejects keypoint-based poses with a reprojection error above the configured threshold of 8 pixels.

Adjust the object position or improve the lighting and ensure that the required keypoints are visible.

## 15. Limitations

- The Raspberry Pi has limited processing power compared with a GPU-based computer.
- Live image processing is relatively slow.
- Detection performance depends on lighting, object orientation and background.
- Partial occlusion can affect keypoint detection.
- Stapler pose estimation is less consistent than the other objects.
- Incorrect keypoint predictions can cause pose estimation errors.
- High dataset evaluation scores do not guarantee accurate live 3D pose estimation.
- Camera calibration and physical keypoint measurements affect pose accuracy.
- Reproducing model training requires authorised access to the Roboflow dataset.

## 16. Individual Contributions

### Zuhayra Koheeallee

- System design and implementation.
- Raspberry Pi and Docker environment configuration.
- Camera calibration and image acquisition.
- ArUco marker detection and pose estimation.
- Dataset preparation and initial keypoint annotation.
- Definition and measurement of 3D object keypoints.
- Providing annotation examples and guidance to the group member.
- Reviewing and assisting with the correction of incorrect keypoint annotations.
- YOLO model training, validation and testing using Google Colab.
- NCNN model conversion and deployment on Raspberry Pi.
- ROS2 integration and TF broadcasting.
- RViz configuration and visualisation.
- System troubleshooting and performance optimisation.
- Individual object detection and movement tracking tests.
- Simultaneous detection and different-background testing.
- GitHub repository management.
- Final system verification and demonstration video recording.

### Ayush

- Assisted with dataset keypoint annotation under Zuhayra's guidance.
- Revised incorrect keypoint annotations following feedback and assistance from Zuhayra.

## 17. Acknowledgements

The project was developed using the starter files and practical materials provided for the PDE3802 module at Middlesex University.

The starter implementation was configured and extended for the five selected physical objects.

## 18. References

- ROS2 Jazzy: https://docs.ros.org/en/jazzy/
- OpenCV: https://docs.opencv.org/
- Ultralytics YOLO: https://docs.ultralytics.com/
- Roboflow: https://roboflow.com/
- NCNN: https://github.com/Tencent/ncnn
- Docker: https://docs.docker.com/
