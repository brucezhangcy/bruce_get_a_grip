#!/bin/bash

# Integrated Remote Setup Script for Get-A-Grip Project
# This script will install conda and set up both required environments

set -e  # Exit on any error

echo "=== Get-A-Grip Integrated Remote Setup Script ==="
echo "This script will:"
echo "1. Install Anaconda (full distribution)"
echo "2. Create get_a_grip environment with PyTorch and ML tools"
echo "3. Create objaverse environment with exact package versions"
echo "4. Install all required packages"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Install Anaconda if not present
if ! command_exists conda; then
    echo "Installing Anaconda (full distribution)..."
    wget -q https://repo.anaconda.com/archive/Anaconda3-2024.02-1-Linux-x86_64.sh -O anaconda.sh
    chmod +x anaconda.sh
    ./anaconda.sh -b -p $HOME/anaconda3
    rm anaconda.sh
    
    # Initialize conda
    $HOME/anaconda3/bin/conda init bash
    export PATH="$HOME/anaconda3/bin:$PATH"
    
    # Reload bash profile
    source ~/.bashrc 2>/dev/null || true
    
    echo "Anaconda installed successfully!"
else
    echo "Conda already installed, skipping..."
fi

# Ensure conda is in PATH
export PATH="$HOME/anaconda3/bin:$PATH"

# Initialize conda for bash (in case it's not initialized)
eval "$(conda shell.bash hook)"

# Update conda
echo "Updating conda..."
conda update -n base -c defaults conda -y

# Configure conda channels
echo "Configuring conda channels..."
conda config --add channels conda-forge
conda config --set channel_priority strict

# ===== CREATE GET_A_GRIP ENVIRONMENT =====
echo "\n=== Setting up get_a_grip environment ==="
echo "Creating get_a_grip environment with Python 3.8 (required for IsaacGym compatibility)..."
conda create -n get_a_grip python=3.8 -y

# Activate get_a_grip environment and install packages
echo "Installing packages in get_a_grip environment..."
conda activate get_a_grip

# Install specific PyTorch version with CUDA support (matching installation.md)
echo "Installing PyTorch 2.1.2 with CUDA 11.8..."
python -m pip install --upgrade pip
pip install torch==2.1.2+cu118 torchvision==0.16.2+cu118 --extra-index-url https://download.pytorch.org/whl/cu118
conda install -c "nvidia/label/cuda-11.8.0" cuda-toolkit -y

# Install setuptools to avoid packaging issues
pip install setuptools==69.5.1

# Install nerf-studio and related packages
echo "Installing nerf-studio..."
pip install git+https://github.com/NVlabs/tiny-cuda-nn/#subdirectory=bindings/torch
pip install nerfstudio
ns-install-cli

# Install pytorch3d with specific version
echo "Installing pytorch3d..."
pip install --extra-index-url https://miropsota.github.io/torch_packages_builder pytorch3d==0.7.7+pt2.1.2cu118 || echo "Warning: pytorch3d installation failed, trying alternative method..."
pip install "git+https://github.com/facebookresearch/pytorch3d.git" || echo "Warning: pytorch3d installation failed completely"

# Install conda packages (excluding numpy to control version)
conda install -c conda-forge scipy matplotlib opencv pandas scikit-learn seaborn jupyter ipywidgets -y
conda install -c conda-forge trimesh open3d-python pybullet tqdm pyyaml click rich -y
conda install -c conda-forge ffmpeg -y

# Install specific numpy version for IsaacGym compatibility
echo "Installing numpy 1.23.5 for IsaacGym compatibility..."
pip install numpy==1.23.5

# Install BPS (Basis Point Set)
echo "Installing BPS..."
pip install git+https://github.com/sergeyprokudin/bps

# Install main functionality packages
echo "Installing main functionality packages..."
pip install pypose tyro wandb pytorch_kinematics arm_pytorch_utilities mujoco urdf_parser_py pybullet torchviz transforms3d trimesh scipy networkx rtree torchinfo positional_encodings diffusers

# Install plotting and visualization packages
echo "Installing plotting and visualization packages..."
pip install matplotlib plotly kaleido "pyglet<2"

# Install debugging and development packages
echo "Installing debugging and development packages..."
pip install rich ipdb jupyterlab jupytext pandas black clean_loop_timer isaacgym_stubs localscope

# Install additional packages for compatibility
pip install pyrender wandb pytest black flake8 pre-commit

# Try to install kaolin (custom version)
echo "Attempting to install custom kaolin..."
mkdir -p thirdparty
cd thirdparty
git clone --recursive https://github.com/tylerlum/kaolin || echo "Warning: kaolin clone failed"
if [ -d "kaolin" ]; then
    cd kaolin
    git checkout GetAGrip || echo "Warning: kaolin checkout failed"
    pip install -r tools/build_requirements.txt -r tools/viz_requirements.txt -r tools/requirements.txt || echo "Warning: kaolin requirements failed"
    export IGNORE_TORCH_VER=1
    python setup.py develop || echo "Warning: kaolin installation failed"
    cd ..
fi
cd ..

echo "Warning: IsaacGym installation skipped - requires manual download and installation"
echo "Warning: Curobo installation skipped - requires manual setup"

# Install get_a_grip package itself
echo "Installing get_a_grip package..."
pip install -e .

# Set environment variable for isaacgym compatibility
echo "Setting environment variables..."
echo 'export LD_LIBRARY_PATH=${LD_LIBRARY_PATH}:${CONDA_PREFIX}/lib' >> ~/.bashrc

conda deactivate
echo "get_a_grip environment setup complete!"

# ===== CREATE OBJAVERSE ENVIRONMENT =====
echo "\n=== Setting up objaverse environment ==="
echo "Creating objaverse environment with Python 3.9..."
conda create -n objaverse python=3.9 -y

# Activate objaverse environment
echo "Activating objaverse environment..."
conda activate objaverse

# Install packages via pip (matching the exact versions from local environment)
echo "Installing Python packages with exact versions..."
pip install \
    objaverse==0.1.7 \
    pandas==2.3.2 \
    trimesh==4.8.1 \
    matplotlib==3.9.4 \
    numpy==2.0.2 \
    pillow==11.3.0 \
    requests==2.32.5 \
    tqdm==4.67.1 \
    loguru==0.7.3 \
    pyarrow==21.0.0 \
    pyglet==2.1.8 \
    pyparsing==3.2.4 \
    python-dateutil==2.9.0.post0 \
    pytz==2025.2 \
    six==1.17.0 \
    urllib3==2.5.0 \
    zipp==3.23.0 \
    packaging==25.0 \
    tzdata==2025.2

echo "Verifying objaverse installation..."
python -c "import objaverse; print(f'Objaverse version: {objaverse.__version__}')"
python -c "import pandas; print(f'Pandas version: {pandas.__version__}')"
python -c "import trimesh; print(f'Trimesh version: {trimesh.__version__}')"
python -c "import matplotlib; print(f'Matplotlib version: {matplotlib.__version__}')"

conda deactivate
echo "objaverse environment setup complete!"

echo ""
echo "=== Integrated Setup Complete! ==="
echo "Environments created:"
echo "- get_a_grip: Complete project environment with PyTorch 2.1.2, nerf-studio, pytorch3d, BPS, and all dependencies"
echo "- objaverse: Objaverse dataset environment with exact package versions"
echo ""
echo "Installed packages in get_a_grip environment:"
echo "  • PyTorch 2.1.2 with CUDA 11.8 support"
echo "  • nerf-studio with tiny-cuda-nn"
echo "  • pytorch3d for 3D operations"
echo "  • BPS (Basis Point Set) for point cloud processing"
echo "  • Custom kaolin for GPU-accelerated mesh operations"
echo "  • Main functionality: pypose, tyro, wandb, pytorch_kinematics, mujoco, etc."
echo "  • Visualization: matplotlib, plotly, kaleido, pyglet"
echo "  • Development tools: rich, ipdb, jupyterlab, black, etc."
echo "  • get_a_grip package installed in development mode"
echo ""
echo "To use the environments:"
echo "conda activate get_a_grip"
echo "conda activate objaverse"
echo ""
echo "To verify installation:"
echo "conda env list"
echo "conda activate get_a_grip && python -c 'import torch; print(f\"PyTorch: {torch.__version__}\")'"
echo "conda activate get_a_grip && python -c 'import get_a_grip; print(\"get_a_grip package ready!\")'"
echo "conda activate objaverse && python -c 'import objaverse; print(\"Objaverse is ready!\")'" 
echo ""
echo "Manual installation still required for:"
echo "  • IsaacGym: Download from NVIDIA and install manually"
echo "  • Curobo: Follow official installation instructions"
echo ""
echo "Note: If any package installation failed, check the warnings above."
echo "The environment should still be functional for most use cases."
echo ""
echo "Setup completed successfully!"