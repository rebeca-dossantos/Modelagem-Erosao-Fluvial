import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter

# 1. Configuração e parâmetros
class ErosionConfig:
    def __init__(self):
        self.grid_size = 100           
        self.num_droplets = 30000      
        self.max_lifetime = 50         
        self.inertia = 0.1             
        self.capacity_coef = 2.0       
        self.min_slope = 0.01          
        self.erosion_rate = 0.1        
        self.deposition_rate = 0.1     
        self.evaporation_rate = 0.02   
        self.gravity = 9.81            
        self.max_erosion = 0.05        

# 2. Gerador de terno sintético
def generate_complex_terrain(size):
    np.random.seed(42)
    # Inclinação regional (Montanha à esquerda x=0, vale à direita x=N)
    x = np.linspace(2.0, 0.0, size)
    y = np.linspace(1.0, 0.0, size)
    X, Y = np.meshgrid(x, y)
    base_slope = X * 2.0 + Y * 0.5
    
    # Ruído Suave (Montanhas e colinas)
    macro = gaussian_filter(np.random.uniform(-1, 1, (size, size)), sigma=8) * 2.0
    micro = gaussian_filter(np.random.uniform(-1, 1, (size, size)), sigma=2) * 0.5
    
    return base_slope + macro + micro

# 3. Motor principal
class HydraulicErosionEngine:
    def __init__(self, terrain, config):
        self.terrain = terrain.copy()
        self.initial_terrain = terrain.copy()
        self.config = config
        self.size = config.grid_size
        self.sediment_history = []

    def _get_gradient_and_height(self, x, y):
        ix = int(np.clip(x, 0, self.size - 2))
        iy = int(np.clip(y, 0, self.size - 2))
        u, v = x - ix, y - iy
        
        h00 = self.terrain[ix, iy]
        h10 = self.terrain[ix + 1, iy]
        h01 = self.terrain[ix, iy + 1]
        h11 = self.terrain[ix + 1, iy + 1]
        
        gx = (h10 - h00) * (1 - v) + (h11 - h01) * v
        gy = (h01 - h00) * (1 - u) + (h11 - h10) * u
        height = h00 * (1 - u) * (1 - v) + h10 * u * (1 - v) + h01 * (1 - u) * v + h11 * u * v
        return gx, gy, height

    def _modify_terrain(self, x, y, amount):
        # Distribui a erosão/deposição bilineiramente em 4 células para evitar explosões
        ix = int(np.clip(x, 0, self.size - 2))
        iy = int(np.clip(y, 0, self.size - 2))
        u, v = x - ix, y - iy
        
        self.terrain[ix, iy] += amount * (1 - u) * (1 - v)
        self.terrain[ix + 1, iy] += amount * u * (1 - v)
        self.terrain[ix, iy + 1] += amount * (1 - u) * v
        self.terrain[ix + 1, iy + 1] += amount * u * v

    def run_simulation(self):
        total_eroded_mass = 0.0
        
        for i in range(self.config.num_droplets):
            x = np.random.uniform(2, self.size - 3)
            y = np.random.uniform(2, self.size - 3)
            dir_x, dir_y = 0.0, 0.0
            speed, water, sediment = 1.0, 1.0, 0.0
            
            for _ in range(self.config.max_lifetime):
                gx, gy, h = self._get_gradient_and_height(x, y)
                
                # Inércia + Gradiente de Descida
                dir_x = dir_x * self.config.inertia - gx * (1 - self.config.inertia)
                dir_y = dir_y * self.config.inertia - gy * (1 - self.config.inertia)
                
                length = np.hypot(dir_x, dir_y)
                if length > 0:
                    dir_x /= length
                    dir_y /= length
                else:
                    break
                    
                new_x = x + dir_x
                new_y = y + dir_y
                
                if new_x < 1 or new_x >= self.size - 2 or new_y < 1 or new_y >= self.size - 2:
                    break
                    
                _, _, new_h = self._get_gradient_and_height(new_x, new_y)
                delta_h = h - new_h
                
                slope = max(delta_h, self.config.min_slope)
                capacity = slope * speed * water * self.config.capacity_coef
                
                if delta_h < 0:
                    # Subindo morro: deposita sedimento para preencher o buraco
                    deposit = min(sediment, -delta_h)
                    sediment -= deposit
                    self._modify_terrain(x, y, deposit)
                else:
                    if sediment > capacity:
                        # Excesso de carga: deposita sedimento
                        deposit = (sediment - capacity) * self.config.deposition_rate
                        sediment -= deposit
                        self._modify_terrain(x, y, deposit)
                    else:
                        # Abaixo da capacidade: erode o solo com teto de segurança
                        erode = min((capacity - sediment) * self.config.erosion_rate, delta_h)
                        erode = min(erode, self.config.max_erosion)
                        sediment += erode
                        self._modify_terrain(x, y, -erode)
                        total_eroded_mass += erode
                
                # Física de aceleração e atrito
                speed = np.sqrt(max(0.01, speed**2 + delta_h * self.config.gravity))
                speed = min(speed, 5.0)
                water *= (1 - self.config.evaporation_rate)
                x, y = new_x, new_y
                
            if i % 1000 == 0:
                self.sediment_history.append(total_eroded_mass)

# 4. Dashboard
def generate_paper_dashboard(sim):
    fig = plt.figure(figsize=(14, 10))
    
    # 1. Relevo Inicial
    ax1 = fig.add_subplot(2, 2, 1)
    im1 = ax1.imshow(sim.initial_terrain, cmap='terrain')
    ax1.set_title('A) Topografia Inicial Sintética', fontsize=12, fontweight='bold')
    fig.colorbar(im1, ax=ax1, label='Altitude (m)')
    ax1.axis('off')
    
    # 2. Relevo Erodido (Canais de Rios)
    ax2 = fig.add_subplot(2, 2, 2)
    im2 = ax2.imshow(sim.terrain, cmap='terrain')
    ax2.set_title('B) Topografia Pós-Erosão (Rede de Canais)', fontsize=12, fontweight='bold')
    fig.colorbar(im2, ax=ax2, label='Altitude (m)')
    ax2.axis('off')
    
    # 3. Perfil Transversal 1D (Corte Seccional)
    ax3 = fig.add_subplot(2, 2, 3)
    slice_idx = sim.size // 2
    ax3.plot(sim.initial_terrain[slice_idx, :], label='Original', color='#8b4513', linestyle='--')
    ax3.plot(sim.terrain[slice_idx, :], label='Erodido', color='#1f77b4', linewidth=1.5)
    ax3.set_title(f'C) Corte Transversal do Relevo (Linha y={slice_idx})', fontsize=12, fontweight='bold')
    ax3.set_xlabel('Coordenada X (Espaço)')
    ax3.set_ylabel('Altitude (m)')
    ax3.grid(True, alpha=0.3)
    ax3.legend()
    
    # 4. Curva Temporal de Transporte de Sedimentos
    ax4 = fig.add_subplot(2, 2, 4)
    droplets_axis = np.arange(len(sim.sediment_history)) * 1000
    ax4.plot(droplets_axis, sim.sediment_history, color='#2ca02c', linewidth=2)
    ax4.set_title('D) Massa Total de Sedimento Erodido', fontsize=12, fontweight='bold')
    ax4.set_xlabel('Quantidade de Precipitação (Gotas)')
    ax4.set_ylabel('Massa Acumulada')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()

# 5. main
if __name__ == "__main__":
    print("[1/3] Gerando relevo inicial...")
    config = ErosionConfig()
    base_terrain = generate_complex_terrain(config.grid_size)
    
    print("[2/3] Simulando erosão hidráulica estável...")
    simulation = HydraulicErosionEngine(base_terrain, config)
    simulation.run_simulation()
    
    print("[3/3] Renderizando gráficos...")
    generate_paper_dashboard(simulation)