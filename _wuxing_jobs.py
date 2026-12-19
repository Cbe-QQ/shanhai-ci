# -*- coding: utf-8 -*-
"""Build illustration jobs for the five-element roster."""
import json
from pathlib import Path

OUT = Path(r"D:\project\山海祠\art-wuxing")
JOBS = Path(r"D:\project\山海祠\art-wuxing\jobs.jsonl")

STYLE = (
    "Chinese mythology creature illustration for a card game. "
    "No text, no letters, no watermark, no card border, no UI. "
    "Full body visible, centered, square. "
    "Refined gongbi painting, clean ink contour, mineral pigments, warm rice-paper background. "
    "The creature must be recognizable by silhouette alone."
)

# Each tuple: filename, stage note, subject
ITEMS = [
    # 毕方
    ("01_雏鹤", "early form, small and plain",
     "A small young crane chick standing on TWO legs, pale gray-white down, short neck, no red markings, no fire, timid pose, marsh grass."),
    ("01_赤鹤", "middle form, signature traits half grown",
     "A juvenile crane on TWO legs, body turning cyan with a few red speckles, white beak just appearing, wings half spread, still ordinary crane proportions."),
    ("01_毕方", "final form, imposing",
     "Mythic fire bird Bifang: adult crane standing on exactly ONE leg, vivid cyan body covered in red flame-like markings, pure white beak, the missing leg clearly absent, wings blazing, sparks and wildfire around it, proud and dangerous, dramatic low angle."),
    # 肥遗
    ("02_华蛇", "early form",
     "A plain red mountain snake with NO legs and NO wings, coiled on a rock, simple scales, small."),
    ("02_翼蛇", "middle form",
     "A red serpent that has grown TWO small wings and FOUR short legs, wings not yet full size, crawling on dry stone, transitional creature."),
    ("02_肥遗", "final form, imposing",
     "Drought serpent Feiyi: huge red snake with SIX legs and FOUR broad wings spread wide, body rearing over cracked earth, heat haze,霸气, terrifying scale."),
    # 凤皇
    ("03_丹雏", "early form",
     "A small plain chick-like bird, short tail, dull ochre feathers, no crest, no five colors, standing on one foot of a branch."),
    ("03_五采凤", "middle form",
     "A young phoenix with a short crest beginning to grow and only partial five-color feathers, medium tail, not yet dancing, elegant but unfinished."),
    ("03_凤皇", "final form, imposing",
     "Phoenix Fenghuang: tall bird with a high crest, snake-like neck, full five-color plumage, very long flowing tail, wings open as if singing and dancing, radiant and majestic, not a pheasant."),
    # 文鳐
    ("04_文鱼", "early form",
     "An ordinary carp-like fish with NO wings, blue-gray scales, swimming, simple fins only."),
    ("04_翼鱼", "middle form",
     "A carp whose pectoral fins have become short stubby wing-buds, head still fish-like and dark, not yet flying, half in water."),
    ("04_文鳐", "final form, imposing",
     "Flying fish Wenyao: carp body with FULL bird wings, white head, bright red beak, dark patterned body, flying at night above the sea, moonlit, powerful."),
    # 天吴
    ("05_幼吴", "early form",
     "A young tiger cub whose single head is a human face, only ONE face, short tail, small, sitting."),
    ("05_四首吴", "middle form",
     "A tiger-bodied beast with exactly FOUR human faces clustered at the shoulders, four legs, two tails, still growing, strange but not yet full."),
    ("05_天吴", "final form, imposing",
     "Water god Tianwu: tiger body, EIGHT human faces, multiple tails, blue-yellow fur, standing in storm waves, eight faces clearly visible, awe-inspiring."),
    # 精卫
    ("06_女娃", "early form",
     "A young girl in plain blue robes standing on a seaside rock, human, long black hair, no bird features, quiet and small."),
    ("06_炎鸟", "middle form",
     "A small newly transformed bird, crow-sized, plain dark feathers, white beak and red feet just appearing, head pattern faint, no wood in beak, perched."),
    ("06_精卫", "final form, imposing",
     "Jingwei bird: patterned head, white beak, red feet, wings wide, carrying a branch and a stone over a stormy eastern sea, determined and fierce, larger than the middle form."),
    # 九尾狐
    ("07_幼狐", "early form",
     "A small fox cub with exactly ONE tail, sandy fur, simple and cute, sitting."),
    ("07_九尾", "middle form",
     "A half-grown fox with FIVE tails of uneven length, not yet nine, alert pose, still slender."),
    ("07_九尾狐", "final form, imposing",
     "Nine-tailed fox: adult fox with NINE huge tails fanned like a peacock, sharp eyes, slightly open mouth as if crying like an infant, imposing and uncanny."),
    # 鸾鸟
    ("08_翟雏", "early form",
     "A small young pheasant with a SHORT tail, brown feathers, no five colors, plain."),
    ("08_长尾鸾", "middle form",
     "A pheasant whose tail has grown LONG but only two colors, body still plain, walking, unfinished plumage."),
    ("08_鸾鸟", "final form, imposing",
     "Luan bird: pheasant shape with an extremely LONG trailing tail, full five-color pattern, elegant and noble, clearly a long-tailed pheasant NOT a crested phoenix."),
    # 讙
    ("09_狸形", "early form",
     "An ordinary raccoon-dog like beast with TWO eyes and ONE tail, plain brown fur."),
    ("09_三尾讙", "middle form",
     "A raccoon-dog with ONE eye and TWO tails, the second eye closed into fur, odd but not yet complete."),
    ("09_讙", "final form, imposing",
     "Huan beast: raccoon-dog body, exactly ONE eye in the center of the face, THREE tails, eerie and striking, larger, moonlit rocks."),
    # 驳
    ("10_白马", "early form",
     "A plain white horse with a black tail, NO horn, ordinary horse teeth and hooves, standing."),
    ("10_角马", "middle form",
     "A white horse with black tail and a SHORT horn bud on the forehead, teeth slightly sharper, not yet tiger claws."),
    ("10_驳", "final form, imposing",
     "Beast Bo: white horse body, black tail, ONE long horn, tiger fangs and tiger claws, muscular, fierce, standing over a defeated tiger silhouette in the dust,霸气."),
    # 穷奇
    ("11_牛犊", "early form",
     "A small ordinary calf, smooth hide, NO quills, gentle."),
    ("11_猬牛", "middle form",
     "A young ox whose back has grown short stiff quills like a hedgehog, still bovine face, awkward transitional form."),
    ("11_穷奇", "final form, imposing",
     "Qiongqi: massive ox-like beast covered in long hedgehog quills, mouth open roaring, aggressive stance, dust and menace,霸气."),
    # 刑天
    ("12_持斧者", "early form",
     "A human warrior WITH a head, holding a battle axe and a round shield, plain robes, standing ready, not yet mythic."),
    ("12_无首", "middle form",
     "The same warrior now HEADLESS, neck wound visible, still gripping axe and shield, body tense, eyes not yet moved to the chest."),
    ("12_刑天", "final form, imposing",
     "Xingtian: headless giant, nipples become eyes, navel becomes a mouth, dancing fiercely with axe and shield, wild hair of energy, mythic and霸气."),
    # 狍鸮
    ("13_人面羊", "early form",
     "A sheep body with a human face, eyes still on the FACE, ordinary sheep teeth, calm."),
    ("13_腋目羊", "middle form",
     "Sheep body, human face with blank eye sockets, eyes relocated under the forelegs at the armpits, teeth starting to sharpen."),
    ("13_狍鸮", "final form, imposing",
     "Paoxiao: sheep body, human face, EYES clearly in the armpits, tiger teeth, human-like claws, predatory crouch, frightening and霸气."),
    # 当康
    ("14_豚", "early form",
     "A small ordinary piglet, short snout, NO tusks, round and plain."),
    ("14_牙豚", "middle form",
     "A young pig with TWO short tusks just emerging, slightly larger, still simple."),
    ("14_当康", "final form, imposing",
     "Dangkang: sturdy boar with long curved tusks, confident stance, harvest fields behind it, auspicious but powerful, not cute."),
    # 土蝼
    ("15_羔羊", "early form",
     "A small lamb with NO horns, soft wool, plain."),
    ("15_双角羊", "middle form",
     "A ram with exactly TWO horns, thicker wool, standing on a slope."),
    ("15_土蝼", "final form, imposing",
     "Tulou: huge ram with FOUR thick horns, heavy body, lowered head ready to charge, mountain dust,霸气."),
    # rare
    ("r1_开明", "rare, imposing",
     "Kaiming beast: tiger body with NINE human-faced heads, standing guard before a mountain gate, solemn and powerful."),
    ("r2_英招", "rare, imposing",
     "Yingzhao: horse body, human face, tiger stripes, large bird wings spread, patrolling the sky, majestic."),
    ("r3_夔", "rare, imposing",
     "Kui: blue-gray beast like an ox with NO horns, standing on exactly ONE leg, drum-like presence, storm clouds, strange and strong."),
    ("r4_钦䲹", "rare, imposing",
     "Qinpi as a giant eagle: black markings, white head, red beak, tiger claws, wings spread, war omen, fierce."),
    ("r5_窫窳", "rare, imposing",
     "Yayu: red body, human face, horse hooves, predatory stance, uncanny and powerful."),
    # legend
    ("l1_西王母", "legend, imposing",
     "Queen Mother of the West: human figure with leopard tail and tiger teeth, wild hair, wearing a jade Sheng headdress, commanding presence, jade mountain."),
    ("l2_句芒", "legend, imposing",
     "Goumang: bird body with a human face, riding two dragons, wood and spring growth around, divine and majestic."),
    ("l3_相柳", "legend, imposing",
     "Xiangliu: serpent with NINE human-faced heads, coiled over flooded land, vast and terrifying."),
    ("l4_烛龙", "legend, imposing",
     "Zhulong: colossal red serpent with a human face, eyes open casting daylight, body stretching across mountains, overwhelming scale."),
    ("l5_帝江", "legend, imposing",
     "Dijiang: yellow sack-like divine being, red as cinnabar fire, SIX legs and FOUR wings, NO face and NO eyes, dancing, uncanny and grand."),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with JOBS.open("w", encoding="utf-8") as fh:
        for name, stage, subject in ITEMS:
            prompt = f"{STYLE} Stage: {stage}. Subject: {subject}"
            fh.write(json.dumps({"prompt": prompt, "size": "1024x1024", "quality": "auto", "out": f"{name}.png"}, ensure_ascii=False) + "\n")
    print(len(ITEMS), JOBS)


if __name__ == "__main__":
    main()
