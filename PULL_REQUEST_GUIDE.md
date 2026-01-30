# Pull Request Guide for RLBot Botpack

## ✅ Repository Ready

Your TensorBot v5 is now ready at: `D:\CPPProjects\RLGymPPO_CPP\rlbot\TensorBot-v5`

Git repository initialized with initial commit containing all necessary files.

---

## 📋 Pre-Submission Checklist

### 1. Test Your Bot Locally

```bash
cd D:\CPPProjects\RLGymPPO_CPP\rlbot\TensorBot-v5

# Test in development mode
pip install -r requirements.txt
rlbot run dev.toml
```

**Verify:**
- ✅ Bot loads without errors
- ✅ Bot responds to game state (drives, turns, etc.)
- ✅ Models load correctly for both teams
- ✅ Kickoff behavior works
- ✅ Neural network decision-making functions

### 2. Test Bob Build

```bash
# Make sure Docker is running
bob build bob.toml --out-dir dist

# Check output
ls dist/TensorBot/
```

**Verify:**
- ✅ Build completes without errors
- ✅ `x86_64-unknown-linux-gnu/` directory exists with executable
- ✅ `x86_64-pc-windows-msvc/` directory exists with `.exe`
- ✅ `bot.toml` is present and updated
- ✅ Models, logo, and loadout files are included

### 3. Test Built Package

```powershell
# Install built package
Copy-Item -Recurse dist\TensorBot $env:LOCALAPPDATA\RLBot5\bots\TensorBot

# Test with RLBot
# (Use RLBot GUI or CLI to run the bot)
```

---

## 🚀 Submitting to RLBot Botpack

### Step 1: Fork the Botpack Repository

1. Go to: https://github.com/RLBot/botpack
2. Click **Fork** in the top right
3. Create your fork

### Step 2: Clone Your Fork

```bash
# Clone your fork
git clone https://github.com/YOUR-USERNAME/botpack.git
cd botpack
```

### Step 3: Copy Your Bot

```bash
# Copy TensorBot to the botpack
cp -r "D:\CPPProjects\RLGymPPO_CPP\rlbot\TensorBot-v5" bots/TensorBot

# Or on Windows PowerShell:
Copy-Item -Recurse "D:\CPPProjects\RLGymPPO_CPP\rlbot\TensorBot-v5\*" "botpack\bots\TensorBot"
```

### Step 4: Create Branch and Commit

```bash
cd botpack

# Create a new branch
git checkout -b add-tensorbot

# Add your bot
git add bots/TensorBot/

# Commit
git commit -m "Add TensorBot - Neural network trained on Diablo gameplay

- v5 conversion of classic TensorBot
- PyTorch neural network with 24 state features
- Trained on SSL champion Diablo's gameplay
- Cross-platform via Bob PyInstaller build
- Specializes in 1v1 matches"

# Push to your fork
git push origin add-tensorbot
```

### Step 5: Create Pull Request

1. Go to your fork: `https://github.com/YOUR-USERNAME/botpack`
2. Click **Pull requests** → **New pull request**
3. Select your branch: `add-tensorbot`
4. Click **Create pull request**

### Step 6: Fill Out PR Template

**Title:**
```
Add TensorBot - Classic ML bot for RLBot v5
```

**Description:**
```markdown
## Bot Information

**Name:** TensorBot  
**Developer:** Soren (original) + HappyBavarian07 (v5 conversion)  
**Type:** Neural Network (PyTorch)  
**Specialty:** 1v1  
**Tags:** `ML`, `classic`, `1v1`, `neural-network`

## Description

TensorBot is a neural network-based bot trained on professional gameplay from Diablo (SSL champion). It uses a feedforward neural network with 24 normalized state features to output 8 actions.

## Features

- ✅ Cross-platform build via Bob + PyInstaller
- ✅ Preserves original trained weights from v4
- ✅ Simple geometric kickoff strategy
- ✅ Neural network decision-making post-kickoff
- ✅ Team-specific models (blue/orange)

## Testing

- [x] Tested locally in development mode
- [x] Built successfully with Bob
- [x] Tested built package in RLBot
- [x] Verified both Windows and Linux executables

## Original Bot

Based on: https://github.com/DanielDowns/ArtificialIntelligence/tree/master/RocketLeagueBots/TensorBot

## Additional Notes

This is a v5 conversion of the classic TensorBot from RLBot v4. The neural network architecture and trained weights are preserved from the original implementation.
```

---

## 📝 Important Notes

### Model File Size
Your models are ~24MB each. GitHub has a 100MB file size limit, so you're fine. If you encounter issues, consider:
- Using Git LFS for large files
- Providing download links for models

### Bot Requirements
Ensure your `bot.toml` has:
```toml
[settings]
agent_id = "classic/tensorbot"  # Must be unique in botpack

[details]
developer = "Soren (Python) + HappyBavarian07 (v5 Conversion)"
language = "Python"
tags = ["1v1", "ML", "classic"]
```

### Expected Review Time
- PR review may take a few days to weeks
- Maintainers may request changes
- Be responsive to feedback

---

## 🔧 Common Issues

### Issue: Bob build fails
**Solution:** Ensure Docker is running and you have internet access for dependency downloads.

### Issue: Bot doesn't load in RLBot
**Solution:** Check logs in RLBot, verify `bot.toml` paths are correct.

### Issue: Models not found
**Solution:** Verify models are in `src/models/` and named correctly:
- `blueTorchModel.pt`
- `orangeTorchModel.pt`

### Issue: Git push rejected (file too large)
**Solution:** Use Git LFS:
```bash
git lfs install
git lfs track "*.pt"
git add .gitattributes
git commit -m "Add Git LFS for model files"
git push
```

---

## 📞 Getting Help

- **RLBot Discord**: https://discord.gg/rlbot
- **Botpack Issues**: https://github.com/RLBot/botpack/issues
- **RLBot Documentation**: https://rlbot.org/

---

## 🎉 After Merge

Once your PR is merged:
1. Your bot will be available in the official botpack
2. Users can download it via RLBot
3. It will appear in bot selection menus
4. Consider making updates/improvements over time

---

## Next Steps

1. **Test thoroughly** (checklist above)
2. **Fork botpack** repository
3. **Copy your bot** to `bots/TensorBot`
4. **Create PR** with descriptive title and details
5. **Respond to feedback** from maintainers

Your bot is ready to go! Good luck with your pull request! 🚀
