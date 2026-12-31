"""0-credit local picture source for IN THIS TOWN (creator 2026-12-12).
DreamShaper XL Lightning (SDXL fine-tune, openrail++, HF Lykon/dreamshaper-xl-lightning) on the cloud CPU (bf16, AMX).
Fits 7 GB RAM + an 8 GB swap file: (1) text encoders -> embeddings, freed; (2) UNet + VAE denoise.
  python3 localgen.py prompts.json outdir [keys]              draft/full text-to-image (W, H, STEPS env or per-key w/h/steps)
  python3 localgen.py prompts.json outdir keys --hires indir  img2img upscale pass of indir/<key>.png to HW x HH (env, default 1088x1920)
prompts.json: {"key": {"prompt": "...", "seed": 1, "w": 576, "h": 1008}, ...}
"""
import json, sys, os, time, gc, torch
from PIL import Image
torch.set_num_threads(os.cpu_count())
M = os.environ.get("DSXL", "/root/models/dsxl")
NEG = ("photo, photorealistic, blurry, lowres, jpeg artifacts, deformed, extra limbs, extra fingers, bad hands, bad anatomy, "
       "text, watermark, logo, signature, frame, border, ugly, duplicate, cropped head")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
hires = "--hires" in sys.argv
spec = json.load(open(args[0])); out = args[1]; os.makedirs(out, exist_ok=True)
only = args[2].split(",") if len(args) > 2 and args[2] != "all" else None
indir = args[3] if hires else None
keys = [k for k in spec if (only is None or k in only)]
steps = int(os.environ.get("STEPS", "4")); cfg = float(os.environ.get("CFG", "2.0"))
dW, dH = int(os.environ.get("W", "576")), int(os.environ.get("H", "1008"))
HW, HH = int(os.environ.get("HW", "1088")), int(os.environ.get("HH", "1920"))
strength = float(os.environ.get("STRENGTH", "0.45"))
dt = torch.bfloat16
from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline, DPMSolverMultistepScheduler
from transformers import CLIPTextModel, CLIPTextModelWithProjection, CLIPTokenizer
emb = {}
t0 = time.time()
te = CLIPTextModel.from_pretrained(M, subfolder="text_encoder", variant="fp16", torch_dtype=dt)
te2 = CLIPTextModelWithProjection.from_pretrained(M, subfolder="text_encoder_2", variant="fp16", torch_dtype=dt)
tok = CLIPTokenizer.from_pretrained(M, subfolder="tokenizer"); tok2 = CLIPTokenizer.from_pretrained(M, subfolder="tokenizer_2")
p = StableDiffusionXLPipeline.from_pretrained(M, unet=None, vae=None, text_encoder=te, text_encoder_2=te2, tokenizer=tok, tokenizer_2=tok2, torch_dtype=dt)
with torch.no_grad():
    for k in keys:
        emb[k] = p.encode_prompt(prompt=spec[k]["prompt"], device="cpu", num_images_per_prompt=1,
                                 do_classifier_free_guidance=True, negative_prompt=spec[k].get("neg", NEG))
del p, te, te2; gc.collect()
print(f"encoded {len(keys)} prompts in {time.time()-t0:.0f}s", flush=True)
from diffusers import UNet2DConditionModel, AutoencoderKL
unet = UNet2DConditionModel.from_pretrained(M, subfolder="unet", variant="fp16", torch_dtype=dt)
vae = AutoencoderKL.from_pretrained(M, subfolder="vae", variant="fp16", torch_dtype=torch.float32)
P = StableDiffusionXLImg2ImgPipeline if hires else StableDiffusionXLPipeline
pipe = P.from_pretrained(M, unet=unet, vae=vae, text_encoder=None, text_encoder_2=None, tokenizer=None, tokenizer_2=None, torch_dtype=dt)
pipe.vae.to(torch.float32)
if hires:
    pipe.vae.enable_tiling()
SCHED = os.environ.get("SCHED", "euler")
if SCHED == "euler":  # Lightning-distilled models want trailing timesteps
    from diffusers import EulerDiscreteScheduler
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
elif SCHED == "dpmsde":
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="sde-dpmsolver++", timestep_spacing="trailing")
else:
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="sde-dpmsolver++", use_karras_sigmas=True)
pipe.set_progress_bar_config(disable=True)
for k in keys:
    s = spec[k]; t = time.time()
    pe, ne, pp, npool = emb[k]
    g = torch.Generator("cpu").manual_seed(int(s.get("seed", 1)))
    kw = dict(prompt_embeds=pe, negative_prompt_embeds=ne, pooled_prompt_embeds=pp, negative_pooled_prompt_embeds=npool,
              guidance_scale=s.get("cfg", cfg), generator=g, output_type="latent")
    with torch.no_grad():
        if hires:
            src = Image.open(f"{indir}/{k}.png").convert("RGB").resize((HW, HH), Image.LANCZOS)
            lat = pipe(image=src, strength=s.get("strength", strength), num_inference_steps=int(os.environ.get("HSTEPS", "6")),
                       **kw).images
        else:
            lat = pipe(width=s.get("w", dW), height=s.get("h", dH), num_inference_steps=s.get("steps", steps), **kw).images
        pipe.vae.to(torch.float32)  # img2img casts the VAE back to bf16 after encoding
        lat = lat.to(torch.float32) / pipe.vae.config.scaling_factor
        img = pipe.vae.decode(lat).sample
    img = (img / 2 + 0.5).clamp(0, 1)[0].permute(1, 2, 0).float().numpy()
    Image.fromarray((img * 255).round().astype("uint8")).save(f"{out}/{k}.png")
    print(f"{k}: {time.time()-t:.0f}s", flush=True)
