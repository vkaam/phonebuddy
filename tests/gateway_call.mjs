// Live-only controlled browser call. Supply credentials as JSON on stdin;
// never put them in command arguments or persist them in test artifacts.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve, sep } from 'node:path';

const moduleRoot = process.env.PHONEBUDDY_TEST_MODULES;
if (!moduleRoot) throw new Error('Set PHONEBUDDY_TEST_MODULES to the pinned test node_modules directory');
const require = createRequire(resolve(moduleRoot, 'package.json'));
const { chromium } = require('playwright');
const sipRoot = resolve(moduleRoot, 'sip.js');
let input = '';
for await (const chunk of process.stdin) {
  input += chunk;
  if (input.length > 16384) throw new Error('Input is too large');
}
const config = JSON.parse(input);
for (const name of ['fqdn', 'password', 'turnUsername', 'turnPassword']) {
  if (typeof config[name] !== 'string' || !config[name]) throw new Error(`Missing ${name}`);
}

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url, 'http://127.0.0.1');
    if (url.pathname === '/') {
      res.writeHead(200, { 'content-type': 'text/html' });
      res.end('<!doctype html><title>Controlled gateway call</title>');
      return;
    }
    if (!url.pathname.startsWith('/sip/')) throw new Error('Not found');
    const file = resolve(sipRoot, `.${url.pathname.slice(4)}`);
    if (!file.startsWith(sipRoot + sep) || !file.endsWith('.js')) throw new Error('Not found');
    const content = await readFile(file);
    res.writeHead(200, { 'content-type': 'text/javascript' });
    res.end(content);
  } catch {
    res.writeHead(404);
    res.end();
  }
});

let browser;
try {
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  browser = await chromium.launch({ headless: true, args: [
    '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
    '--autoplay-policy=no-user-gesture-required',
  ] });
  const context = await browser.newContext({ permissions: ['microphone'] });
  const page = await context.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  const result = await page.evaluate(async (options) => {
    const { UserAgent, Registerer, RegistererState, Inviter, SessionState } = await import('/sip/lib/index.js');
    const waitFor = (emitter, expected) => new Promise((accept, reject) => {
      const timer = setTimeout(() => reject(new Error('Timed out waiting for SIP state')), 45000);
      emitter.addListener((state) => {
        if (state === expected) { clearTimeout(timer); accept(); }
        else if (state === SessionState.Terminated || state === RegistererState.Terminated) {
          clearTimeout(timer); reject(new Error('SIP session terminated'));
        }
      });
    });
    const agent = new UserAgent({
      uri: UserAgent.makeURI(`sip:phonebuddy-test@${options.fqdn}`),
      authorizationUsername: 'phonebuddy-test', authorizationPassword: options.password,
      transportOptions: { server: `wss://${options.fqdn}/ws` }, logBuiltinEnabled: false,
      sessionDescriptionHandlerFactoryOptions: { peerConnectionConfiguration: {
        iceTransportPolicy: 'relay', iceServers: [{
          urls: `turns:${options.fqdn}:5349?transport=tcp`,
          username: options.turnUsername, credential: options.turnPassword,
        }],
      } },
    });
    await agent.start();
    const registerer = new Registerer(agent);
    const registered = waitFor(registerer.stateChange, RegistererState.Registered);
    await registerer.register();
    await registered;
    const extension = options.extension === '700' ? '700' : '701';
    const session = new Inviter(agent, UserAgent.makeURI(`sip:${extension}@${options.fqdn}`), {
      sessionDescriptionHandlerOptions: { constraints: { audio: true, video: false } },
    });
    const established = waitFor(session.stateChange, SessionState.Established);
    await session.invite();
    await established;
    const pc = session.sessionDescriptionHandler.peerConnection;
    const audio = new AudioContext();
    const remote = new MediaStream(pc.getReceivers().map((receiver) => receiver.track).filter(Boolean));
    const analyser = audio.createAnalyser();
    audio.createMediaStreamSource(remote).connect(analyser);
    await audio.resume();
    let peak = 0;
    for (let i = 0; i < 50; i++) {
      await new Promise((ok) => setTimeout(ok, 200));
      const samples = new Float32Array(analyser.fftSize);
      analyser.getFloatTimeDomainData(samples);
      peak = Math.max(peak, Math.sqrt(samples.reduce((sum, n) => sum + n * n, 0) / samples.length));
    }
    const reports = await pc.getStats();
    let sent = 0; let received = 0; let relay = false;
    reports.forEach((item) => {
      if (item.type === 'outbound-rtp' && item.kind === 'audio') sent += item.bytesSent || 0;
      if (item.type === 'inbound-rtp' && item.kind === 'audio') received += item.bytesReceived || 0;
      if (item.type === 'transport' && item.selectedCandidatePairId) {
        const pair = reports.get(item.selectedCandidatePairId);
        relay = reports.get(pair?.localCandidateId)?.candidateType === 'relay';
      }
    });
    await session.bye();
    await registerer.unregister();
    await agent.stop();
    await audio.close();
    if (!relay || sent <= 0 || received <= 0 || peak <= 0.001) throw new Error('Media or forced TURN validation failed');
    return { relay, audioBytesSent: sent, audioBytesReceived: received, receivedAudioRmsPeak: peak };
  }, config);
  console.log(JSON.stringify(result));
} catch {
  // Avoid accidentally emitting SIP authorization or ICE credentials.
  console.error('Controlled gateway call failed; inspect redacted gateway diagnostics.');
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
  server.close();
}
