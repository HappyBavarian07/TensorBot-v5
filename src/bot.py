import os
import sys
import numpy as np
from rlbot.flat import ControllerState, GamePacket, MatchPhase
from rlbot.managers import Bot
from rlbot_flatbuffers import GamePacket

try:
    import torch
except ImportError:
    sys.path.insert(0, "../../torch-archive")
    import torch



class TensorBot(Bot):
    controls = ControllerState()
    is_kickoff = True
    model = None

    def initialize(self):
        cur_dir = os.path.dirname(os.path.realpath(__file__))

        if self.team == 0:
            model_path = os.path.join(cur_dir, "models", "blueTorchModel_jit.pt")
        else:
            model_path = os.path.join(cur_dir, "models", "orangeTorchModel_jit.pt")

        if not os.path.exists(model_path):
            self.logger.error(f"Model not found: {model_path}")
            return

        self.logger.info(f"Loading model: {model_path}")

        self.model = torch.jit.load(model_path, map_location=torch.device('cpu'))

        self.model.eval()

        self.logger.info(f"TensorBot Ready - Team: {self.team}, Index: {self.index}")

    def get_output(self, packet: GamePacket) -> ControllerState:
        if len(packet.balls) == 0 or packet.match_info.match_phase in {
            MatchPhase.Inactive,
            MatchPhase.Paused,
            MatchPhase.Countdown,
            MatchPhase.Replay,
        }:
            return self.controls

        if packet.match_info.match_phase != MatchPhase.Kickoff:
            self.is_kickoff = False

        player = packet.players[self.index]
        ball = packet.balls[0]

        if packet.match_info.match_phase == MatchPhase.Kickoff or self.is_kickoff:
            return self.do_kickoff(player, ball)

        return self.do_neural_network(player, ball, packet)

    def do_kickoff(self, player, ball):
        self.controls.throttle = 1
        self.controls.boost = True

        car_pos = player.physics.location
        ball_pos = ball.physics.location

        dx = car_pos.x - ball_pos.x
        dy = car_pos.y - ball_pos.y

        car_angle = np.degrees(np.arctan2(dy, dx))
        car_angle = (car_angle + 360) % 360

        ori = np.degrees(player.physics.rotation.yaw)
        ori = (((ori + 360) % 360) + 180) % 360

        threshold = 4.0
        angle_diff = ori - car_angle

        if abs(angle_diff) > threshold:
            if angle_diff < 0:
                self.controls.steer = 0.3
            else:
                self.controls.steer = -0.3
        else:
            self.controls.steer = 0

        return self.controls

    def do_neural_network(self, my_car, ball, packet):
        if self.model is None:
            self.controls.throttle = 1
            return self.controls

        state_list = []
        phys = my_car.physics

        state_list.append(float(self.team))

        state_list.append(phys.location.x / 4096.0)
        state_list.append(phys.location.y / 5120.0)
        state_list.append(phys.location.z / 2044.0)

        state_list.append(phys.rotation.pitch / (np.pi / 2.0))
        state_list.append(phys.rotation.yaw / np.pi)
        state_list.append(phys.rotation.roll / np.pi)

        state_list.append(phys.velocity.x / 2300.0)
        state_list.append(phys.velocity.y / 2300.0)
        state_list.append(phys.velocity.z / 2300.0)

        state_list.append(phys.angular_velocity.x / 5.5)
        state_list.append(phys.angular_velocity.y / 5.5)
        state_list.append(phys.angular_velocity.z / 5.5)

        state_list.append(float(my_car.air_state == 0)) # on_ground. Hack around missing has_wheel_contact i think
        state_list.append(float(my_car.is_supersonic))
        state_list.append(float(my_car.has_jumped))
        state_list.append(float(my_car.has_double_jumped))
        state_list.append(my_car.boost / 100.0)

        state_list.append(ball.physics.location.x / 4096.0)
        state_list.append(ball.physics.location.y / 5120.0)
        state_list.append(ball.physics.location.z / 2044.0)

        state_list.append(ball.physics.velocity.x / 6000.0)
        state_list.append(ball.physics.velocity.y / 6000.0)
        state_list.append(ball.physics.velocity.z / 6000.0)

        state_tensor = torch.tensor(state_list, dtype=torch.float32).unsqueeze(0)

        with torch.no_grad():
            action_probs = self.model(state_tensor)

        if isinstance(action_probs, (list, tuple)):
            steer_tensor = action_probs[0]
            euler_tensor = action_probs[1]
            jump_tensor = action_probs[2]
            boost_tensor = action_probs[3]

            self.controls.throttle = float(np.clip(steer_tensor[0][0].item(), -1, 1))
            self.controls.steer = float(np.clip(steer_tensor[0][1].item(), -1, 1))
            self.controls.pitch = float(np.clip(euler_tensor[0][0].item(), -1, 1))
            self.controls.yaw = float(np.clip(euler_tensor[0][1].item(), -1, 1))
            self.controls.roll = float(np.clip(euler_tensor[0][2].item(), -1, 1))
            self.controls.boost = bool(boost_tensor[0][0].item() > 0.5)
            self.controls.jump = bool(jump_tensor[0][0].item() > 0.5)
            self.controls.handbrake = False
        else:
            action = action_probs.squeeze().numpy()
            self.controls.throttle = float(np.clip(action[0], -1, 1))
            self.controls.steer = float(np.clip(action[1], -1, 1))
            self.controls.pitch = float(np.clip(action[2], -1, 1))
            self.controls.yaw = float(np.clip(action[3], -1, 1))
            self.controls.roll = float(np.clip(action[4], -1, 1))
            self.controls.jump = bool(action[5] > 0.5)
            self.controls.boost = bool(action[6] > 0.5)
            self.controls.handbrake = bool(action[7] > 0.5)

        return self.controls


if __name__ == '__main__':
    TensorBot("soren/tensorbot").run()