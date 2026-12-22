const fs = require('fs');
const file = 'frontend/src/components/CosmicScene.tsx';
let content = fs.readFileSync(file, 'utf8');
content = content.replace(/<sprite position=/g, '<sprite raycast={() => null} position=');
fs.writeFileSync(file, content);
