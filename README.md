# TensorBot

A neural network-based Rocket League bot for RLBot v5, trained on professional gameplay recordings.

## About

TensorBot uses a feedforward neural network trained on Diablo (SSL champion) gameplay to make decisions in 1v1 matches. The bot processes 24 normalized state features (car and ball physics) and outputs 8 continuous/discrete actions.

## Quick Start

### Building with Bob

```bash
bob build bob.toml --out-dir dist
```

This will create a cross-platform package in `dist/TensorBot/` with executables for both Windows and Linux.

### Local Development (No Build)

```bash
pip install -r requirements.txt
python src/bot.py
```

Use `dev.toml` for testing:
```bash
rlbot run dev.toml
```

## Structure

```
TensorBot/
├── bob.toml              # Bob build configuration
├── dev.toml              # Development match configuration
├── requirements.txt      # Python dependencies
├── README.md             # This file
└── src/
    ├── bot.py            # Main bot implementation
    ├── bot.toml          # RLBot v5 bot configuration
    ├── logo.png          # Bot logo
    ├── loadout.toml      # Car appearance configuration
    └── models/
        ├── blueTorchModel.pt   # Neural network for blue team
        └── orangeTorchModel.pt # Neural network for orange team
```

## Requirements

- **Python**: 3.11+
- **Docker**: For cross-platform builds with Bob
- **Bob**: Install via `cargo install bob`

## How It Works

### State Input (24 features)
- **Car State**: Position (x,y,z), rotation (pitch,yaw,roll), velocity, angular velocity
- **Car Flags**: Has wheel contact, supersonic, jumped, double jumped, boost amount
- **Ball State**: Position, velocity

All values are normalized to [-1, 1] range using arena/physics constants.

### Actions (8 outputs)
- **Continuous**: Throttle, steer, pitch, yaw, roll
- **Binary**: Jump, boost, handbrake

### Kickoff Behavior
Simple geometric approach that drives toward the ball with steering correction until ball is touched.

### Neural Network
After kickoff, the trained model takes over with decisions based on the normalized state.

## Building for Distribution

Bob handles the complete build process:
1. Creates Docker container with Python + dependencies
2. Compiles with PyInstaller for both platforms
3. Bundles models and configuration files
4. Outputs platform-specific executables

## Installation

After building:
```powershell
# Windows
Copy-Item -Recurse dist\TensorBot $env:LOCALAPPDATA\RLBot5\bots\TensorBot

# Or manually copy to:
# %LOCALAPPDATA%\RLBot5\bots\TensorBot\
```

```bash
# Linux
cp -r dist/TensorBot ~/.local/share/RLBot5/bots/TensorBot/
```

## Credits

- **Original Bot**: Soren - [Original TensorBot](https://github.com/DanielDowns/ArtificialIntelligence/tree/master/RocketLeagueBots/TensorBot)
- **v5 Conversion**: HappyBavarian07
- **Training Data**: Based on Diablo gameplay

## License

MIT License - See original repository for details.

## Tags

`1v1` `ML` `classic` `neural-network` `pytorch`
