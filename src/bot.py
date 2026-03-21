import math
import os
import sys
import importlib

import numpy as np
from rlbot.managers import Bot
from rlbot_flatbuffers import GamePacket, ControllerState, MatchPhase


def _torch_archive_candidates():
    roots = [
        os.path.dirname(os.path.realpath(__file__)),
        getattr(sys, "_MEIPASS", None),
        os.getcwd(),
    ]
    rel_paths = [
        ("torch-archive",),
        ("..", "torch-archive"),
        ("..", "..", "torch-archive"),
        ("..", "..", "..", "torch-archive"),
    ]

    candidates = []
    for root in roots:
        if not root:
            continue
        for rel in rel_paths:
            path = os.path.abspath(os.path.join(root, *rel))
            if path not in candidates:
                candidates.append(path)
    return candidates


def _import_torch():
    try:
        torch_module = importlib.import_module("torch")
        if hasattr(torch_module, "load") and hasattr(torch_module, "tensor"):
            return torch_module
    except ImportError:
        pass

    sys.modules.pop("torch", None)

    for path in _torch_archive_candidates():
        if not os.path.isdir(path):
            continue
        if path not in sys.path:
            sys.path.insert(0, path)
        try:
            torch_module = importlib.import_module("torch")
            if hasattr(torch_module, "load") and hasattr(torch_module, "tensor"):
                return torch_module
            sys.modules.pop("torch", None)
        except ImportError:
            continue

    raise ImportError("Unable to import a valid torch module with load/tensor support")


torch = _import_torch()


class TensorBot(Bot):
    model = None

    def __init__(self):
        super().__init__("soren/tensorbot")
        self.controller_state = ControllerState()
        self.kickoff_touched = False
        self.kickoff_start_time = -1.0
        self.kickoff_touch_time = -1.0
        self.kickoff_steer = 0.0
        self.last_match_phase = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def initialize(self):
        cur_dir = os.path.dirname(os.path.realpath(__file__))
        if self.team == 0:
            model_path = os.path.join(cur_dir, "models", "blueTorchModel.pt")
        else:
            model_path = os.path.join(cur_dir, "models", "orangeTorchModel.pt")

        if not os.path.exists(model_path):
            self.logger.error(f"Model not found: {model_path}")
            return

        try:
            self.model = torch.jit.load(model_path, map_location=self.device)
            self.model.eval()
        except Exception as exc:
            self.logger.error(f"Failed to load TorchScript model: {model_path}")
            self.logger.error(str(exc))
            return

        self.kickoff_touched = False
        self.kickoff_start_time = -1.0
        self.kickoff_touch_time = -1.0
        self.kickoff_steer = 0.0
        self.last_match_phase = None

        self.logger.info(f"TensorBot Ready - Team: {self.team}, Index: {self.index}")

    def get_output(self, packet: GamePacket) -> ControllerState:
        self.controller_state = ControllerState()

        match_phase = packet.match_info.match_phase
        game_seconds = packet.match_info.seconds_elapsed

        if self.last_match_phase != match_phase:
            if match_phase == MatchPhase.Kickoff:
                self.kickoff_touched = False
                self.kickoff_start_time = game_seconds
                self.kickoff_touch_time = -1.0
                self.kickoff_steer = 0.0
            self.last_match_phase = match_phase

        if len(packet.balls) == 0 or match_phase in {
            MatchPhase.Paused,
            MatchPhase.Countdown,
            MatchPhase.Replay,
            MatchPhase.Inactive,
            MatchPhase.GoalScored,
        }:
            return self.controller_state

        player = packet.players[self.index]
        ball = packet.balls[0]

        if not self.kickoff_touched:
            for idx, p in enumerate(packet.players):
                if p.latest_touch is not None:
                    touch_time = p.latest_touch.game_seconds
                    if touch_time >= self.kickoff_start_time and touch_time > self.kickoff_touch_time:
                        self.kickoff_touched = True
                        self.kickoff_touch_time = touch_time
                        break

        if not self.kickoff_touched:
            self.controller_state.throttle = 1
            self.controller_state.boost = True

            car_pos = player.physics.location
            ball_pos = ball.physics.location

            y_pos = car_pos.y
            x_pos = car_pos.x
            ball_y = ball_pos.y
            ball_x = ball_pos.x

            car_angle = math.degrees(math.atan2(y_pos - ball_y, x_pos - ball_x))
            car_angle = (car_angle + 360) % 360

            ori = math.degrees(player.physics.rotation.yaw)
            ori = (((ori + 360) % 360) + 180) % 360

            threshold = 4.0
            angle_diff = ori - car_angle

            if abs(angle_diff) > threshold:
                if angle_diff < 1:
                    self.kickoff_steer = 0.3
                elif angle_diff > 1:
                    self.kickoff_steer = -0.3

            self.controller_state.steer = self.kickoff_steer
        else:
            state_list = []
            phys = player.physics

            state_list.append(float(self.team))

            state_list.append(phys.location.x / 4096.0)
            state_list.append(phys.location.y / 5120.0)
            state_list.append(phys.location.z / 2044.0)

            state_list.append(phys.rotation.pitch / (math.pi / 2.0))
            state_list.append(phys.rotation.yaw / math.pi)
            state_list.append(phys.rotation.roll / math.pi)

            state_list.append(phys.velocity.x / 2300.0)
            state_list.append(phys.velocity.y / 2300.0)
            state_list.append(phys.velocity.z / 2300.0)

            state_list.append(phys.angular_velocity.x / 5.5)
            state_list.append(phys.angular_velocity.y / 5.5)
            state_list.append(phys.angular_velocity.z / 5.5)

            state_list.append(float(player.air_state == 0))
            state_list.append(float(player.is_supersonic))
            state_list.append(float(player.has_jumped))
            state_list.append(float(player.has_double_jumped))
            state_list.append(player.boost / 100.0)

            state_list.append(ball.physics.location.x / 4096.0)
            state_list.append(ball.physics.location.y / 5120.0)
            state_list.append(ball.physics.location.z / 2044.0)

            state_list.append(ball.physics.velocity.x / 6000.0)
            state_list.append(ball.physics.velocity.y / 6000.0)
            state_list.append(ball.physics.velocity.z / 6000.0)

            state_tensor = torch.tensor(np.array(state_list), dtype=torch.float32, device=self.device).unsqueeze(0)

            steer_tensor, euler_tensor, jump_tensor, boost_tensor = self.model(state_tensor)

            raw_jump = jump_tensor[0][0].item()
            raw_boost = boost_tensor[0][0].item()

            self.controller_state.throttle = torch.clip(steer_tensor[0][0], -1, 1).item()
            self.controller_state.steer = torch.clip(steer_tensor[0][1], -1, 1).item()

            self.controller_state.pitch = torch.clip(euler_tensor[0][0], -1, 1).item()
            self.controller_state.yaw = torch.clip(euler_tensor[0][1], -1, 1).item()
            self.controller_state.roll = torch.clip(euler_tensor[0][2], -1, 1).item()

            if raw_boost > 0.5:
                self.controller_state.boost = True
            else:
                self.controller_state.boost = False

            if raw_jump > 0.5:
                self.controller_state.jump = True
            else:
                self.controller_state.jump = False

        return self.controller_state


if __name__ == '__main__':
    TensorBot().run()
