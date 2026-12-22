const fs = require('fs');
const file = 'frontend/src/components/CosmicScene.tsx';
let content = fs.readFileSync(file, 'utf8');
content = content.replace(/<Line /g, '<Line raycast={() => null} ');
fs.writeFileSync(file, content);
