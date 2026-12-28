// Copy this file to config.js and fill in your values from the SAM outputs.
window.APP_CONFIG = {
  region: "us-east-1",
  cognitoDomain: "todo-api-123456789012-us-east-1.auth.us-east-1.amazoncognito.com",
  clientId: "YOUR_USER_POOL_CLIENT_ID",
  redirectUri: "https://YOUR_CLOUDFRONT_DOMAIN/index.html",
  apiBaseUrl: "https://YOUR_API_ID.execute-api.us-east-1.amazonaws.com/Prod",
  scopes: "openid email profile",
};
