import numpy as np


class RigidBody:
    """Corps rigide simple : masse, position, vitesse, accélération"""
    
    def __init__(self, name: str, mass: float = 1.0):
        self.name = name
        self.mass = mass
        
        # Vecteurs 3D (numpy pour performance future)
        self.position = np.array([0.0, 0.0, 0.0])  # x, y, z
        self.velocity = np.array([0.0, 0.0, 0.0])
        self.acceleration = np.array([0.0, 0.0, 0.0])
        
        # Taille pour affichage (cube 1m × 1m × 1m par défaut)
        self.size = 1.0
    
    def apply_force(self, force: np.ndarray):
        """F = ma → a = F/m"""
        self.acceleration += force / self.mass
    
    def reset_forces(self):
        """Remet accélération à zéro (appelé chaque frame)"""
        self.acceleration = np.array([0.0, 0.0, 0.0])
    
    def get_state(self):
        """Retourne données pour affichage"""
        return {
            'position': self.position.copy(),
            'velocity': self.velocity.copy(),
            'size': self.size
        }