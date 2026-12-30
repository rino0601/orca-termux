// Termux/glibc-runner compatibility shim for Orca's bundled Node.
'use strict';
const fs = require('node:fs');

// Refresh managed CLI launchers now and whenever serve regenerates them.
if (require.main === module || process.argv[2] === 'serve') {
  const dir = process.env.HOME + '/.config/orca/cli/bin';
  const names = ['orca', 'orca-ide'];
  const shell = "#!" + process.env.PREFIX + "/bin/sh";
  fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
  function repairCli() {
    for (const name of names) {
      const file = dir + '/' + name;
      const tmp = file + '.termux-' + process.pid;
      try {
        const stat = fs.lstatSync(file);
        if (!stat.isFile()) continue;
        const src = fs.readFileSync(file, 'utf8');
        if (!src.startsWith('#!/usr/bin/env sh\n') && !src.startsWith(shell + '\n')) continue;
        let out = shell + src.slice(src.indexOf('\n'));
        // The bundled Node path includes a hash that changes across releases.
        if (require.main === module && src.includes('/orcad/out/cli/index.js')) {
          out = out.replace(/^exec '[^'\n]+\/runtimes\/node-[a-f0-9]+\/bin\/node' /m,
            () => "exec '" + process.execPath + "' ");
        }
        if (out === src) continue;
        fs.writeFileSync(tmp, out, { flag: 'wx', mode: stat.mode & 0o777 });
        try {
          if (fs.lstatSync(file).ino === stat.ino) fs.renameSync(tmp, file);
        } finally {
          fs.rmSync(tmp, { force: true });
        }
      } catch (err) {
        if (err.code !== 'ENOENT') throw err;
      }
    }
  }
  if (require.main === module) {
    repairCli();
  } else {
    const warn = err => console.error('Orca CLI repair:', err.message);
    let timer;
    try {
      fs.watch(dir, { persistent: false }, (_, name) => {
        if (name && !names.includes(name)) return;
        clearTimeout(timer);
        timer = setTimeout(() => {
          try { repairCli(); } catch (err) { warn(err); }
        }, 100);
      }).on('error', warn);
      repairCli();
    } catch (err) { warn(err); }
  }
}

const wrapper = process.env.ORCA_TERMUX_NODE_WRAPPER;
if (wrapper) {
  try { process.execPath = wrapper; } catch {}
}

// Some Android filesystems reject hard links. Copy or rename only on permission errors.
const origLinkSync = fs.linkSync;
if (typeof origLinkSync === 'function' && process.env.ORCA_NO_LINK_SHIM !== '1') {
  fs.linkSync = function linkSyncCompat(src, dst, ...rest) {
    try {
      return origLinkSync.call(this, src, dst, ...rest);
    } catch (err) {
      if (err && (err.code === 'EACCES' || err.code === 'EPERM')) {
        let st;
        try { st = fs.lstatSync(src); } catch {}
        if (st && (st.isSocket() || st.isDirectory())) {
          try {
            fs.lstatSync(dst);
            throw Object.assign(new Error(`EEXIST: ${dst}`), { code: 'EEXIST' });
          } catch (dstErr) {
            if (dstErr.code !== 'ENOENT') throw dstErr;
          }
          return fs.renameSync(src, dst);
        }
        return fs.copyFileSync(src, dst, fs.constants.COPYFILE_EXCL);
      }
      throw err;
    }
  };
}
