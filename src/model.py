import torch
from torch import nn
from torchvision import models

class Mreza(nn.Module):
    def __init__(self, gotove=True):
        super().__init__()
        if gotove:
            tezine = models.ConvNeXt_Small_Weights.IMAGENET1K_V1
        else:
            tezine = None
        self.okosnica = models.convnext_small(weights=tezine, stochastic_depth_prob=0.1).features
        self.glava = nn.Sequential(
            nn.Conv2d(768, 256, kernel_size=3, padding=1),
            nn.GELU(),
            nn.Conv2d(256, 5, kernel_size=1),
        )
    def forward(self,slike):
        osobine = self.okosnica(slike)
        return self.glava(osobine)
if __name__ == "__main__":
    mreza  = Mreza()
    slike = torch.zeros(2,3,288,512)
    print(mreza(slike).shape)