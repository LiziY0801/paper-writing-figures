// Private builder for method_pptx.py. Coordinates in the spec are PDF points.
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import fs from "node:fs/promises";

const [input, output] = process.argv.slice(2);
const require = createRequire(import.meta.url);
const { Presentation, PresentationFile } = await import(
  pathToFileURL(require.resolve("@oai/artifact-tool")).href
);
const data = JSON.parse(await fs.readFile(input, "utf8"));
const px = value => value * 96 / 72;
const rect = ([x,y,w,h]) => ({ left:px(x), top:px(y), width:px(w), height:px(h) });
const pres = Presentation.create({slideSize:{ width:px(data.width), height:px(data.height) }});
const slide = pres.slides.add();
slide.background.fill = "#FFFFFF";
const parts = new Map();
const none = { fill:"none", style:"solid", width:0 };
for (const item of data.parts) {
  const options = {
    name:item.name, geometry:item.geometry, position:rect(item.bounds),
    fill:item.fill, line:item.stroke === "none" ? none : {
      fill:item.stroke, width:px(item.weight), style:item.dashed ? "dashed" : "solid"
    }
  };
  if (item.radius) options.borderRadius = px(item.radius);
  const shape = slide.shapes.add(options);
  if (item.text) {
    shape.text = item.text;
    shape.text.style = {
      typeface:item.family, fontSize:item.size+"pt", bold:item.bold, italic:item.italic,
      color:item.color, alignment:item.align, verticalAlignment:"middle",
      autoFit:"none", wrap:"none", insets:0
    };
  }
  parts.set(item.name, shape);
}
for (const edge of data.edges) {
  const link = slide.shapes.connect(parts.get(edge.from), parts.get(edge.to), {
    fromSide:edge.fromSide, toSide:edge.toSide, kind:edge.kind,
    line:{fill:edge.stroke, width:px(edge.weight), style:edge.dashed ? "dashed" : "solid"},
    tail:{type:"triangle", width:"med", length:"med"}
  });
  link.name = edge.name;
}
if (data.notes) {
  slide.speakerNotes.text = [
    {runs:[{run:"Sources", textStyle:{bold:true}}]},
    {bulletCharacter:"•", marginLeft:228600, indent:-114300, spaceAfter:0, runs:[data.notes]}
  ];
}
await (await PresentationFile.exportPptx(pres)).save(output);
