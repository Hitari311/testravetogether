// Netflix only plays in an app whose DRM engine is "VMP-signed" by castLabs (free EVS service).
// Runs after packing, before the installer is made. Skips quietly when no EVS account is set up.
const { execSync } = require('child_process');

exports.default = async function (context) {
  if (!process.env.EVS_ACCOUNT_NAME || !process.env.EVS_PASSWD) {
    console.log('EVS account not configured: skipping VMP signing (Netflix will not play)');
    return;
  }
  execSync(`python -m castlabs_evs.vmp sign-pkg "${context.appOutDir}"`, { stdio: 'inherit' });
};
