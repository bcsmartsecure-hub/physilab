import numpy as np
from engine.physics.entities import RigidBody


class EulerIntegrator:
    """Intégration Euler explicite : simple, suffisant pour démarrer"""
    
    def __init__(self, dt: float = 0.016):  # ~60 FPS
        self.dt = dt  # pas de temps en secondes
    
    def step(self, body: RigidBody):
        """Un pas d'intégration"""
        # v(t+dt) = v(t) + a(t)*dt
        body.velocity += body.acceleration * self.dt
        
        # p(t+dt) = p(t) + v(t+dt)*dt
        body.position += body.velocity * self.dt
        
        # Reset pour prochaine frame
        body.reset_forces()
    
    def set_dt(self, dt: float):
        """Change pas de temps (pour slow-motion)"""
        self.dt = dt