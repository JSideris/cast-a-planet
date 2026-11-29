import { copyFile, mkdir, readdir } from "node:fs/promises";
import { specimens } from "../src/catalog.ts";

const root=new URL("../dist/",import.meta.url);
for (const specimen of specimens) {
  if (!/^[a-z0-9-]+$/.test(specimen.id)) throw new Error("Invalid specimen id: " + specimen.id);
  const folder=new URL("worlds/" + specimen.id + "/",root);
  await mkdir(folder, { recursive: true });
  await copyFile(new URL("index.html",root), new URL("index.html",folder));
}
const files = await readdir(new URL("media/",root));
for (const expected of ["hero.jpg","hero.mp4",...specimens.flatMap(s=>[s.image??s.id+".jpg",...s.gallery?.map(([name])=>name)??[]])]) {
  if (!files.includes(expected)) throw new Error("Missing artwork: " + expected);
}
