import loadHighs from './highs.js';
import {planDegree} from './engine.js';

async function resource(name) {
  const response = await fetch(new URL(name, import.meta.url));
  if (!response.ok) throw new Error('The planner could not load its course data or solver.');
  return response;
}

async function startSolver() {
  const compressed = await resource('solver.bin');
  const bytes = await new Response(compressed.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const module = await WebAssembly.compile(bytes);
  // Supply the local compressed build instead of asking the loader to fetch highs.wasm.
  return loadHighs({
    instantiateWasm(imports, receiveInstance) {
      const instance = new WebAssembly.Instance(module, imports);
      receiveInstance(instance);
      return instance.exports;
    },
  });
}

const setup = Promise.all([
  startSolver(),
  resource('catalog.json').then(r => r.json()),
  resource('preparation.json').then(r => r.json()),
  resource('starts.json').then(r => r.json()),
]);

setup.then(() => self.postMessage({ready: true}), () => {
  self.postMessage({error: 'The planner could not start. Reload the page in a current browser.'});
});

self.onmessage = async ({data: {id, input}}) => {
  try {
    const [highs, catalog, preparation, starts] = await setup;
    self.postMessage({id, result: planDegree(highs, catalog, preparation, input, starts)});
  } catch (e) {
    self.postMessage({id, error: e.message || 'The planner could not verify a schedule.'});
  }
};
