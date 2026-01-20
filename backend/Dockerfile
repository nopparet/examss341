FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN mkdir -p logs
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s CMD wget --spider http://localhost:3000/api/demo || exit 1
CMD ["node", "server.js"]