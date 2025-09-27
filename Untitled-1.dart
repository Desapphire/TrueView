// ===== Pin Configuration =====
#include <Arduino.h>
const uint8_t NS_R     = 8,  NS_Y     = 9,  NS_G     = 10;
const uint8_t EW_R     = 11, EW_Y     = 12, EW_G     = 13;
const uint8_t BTN_EMER = 6;
const uint8_t BUZZER   = 7;
const uint8_t NS_TRIG  = 2, NS_ECHO  = 3;
const uint8_t EW_TRIG  = 4, EW_ECHO  = 5;

// ===== Enums =====
enum Lane  { LANE_NS = 0, LANE_EW = 1 };
enum State { NS_GREEN, NS_YELLOW, EW_GREEN, EW_YELLOW };

// ===== Timing Config =====
unsigned long nowMs, stateStart;
const unsigned long baseGreen[2] = {7000, 7000};
const unsigned long minGreen     = 4000;
const unsigned long maxGreen     = 12000;
const unsigned long yellowDur    = 2000;
const float        adaptScale    = 800.0;
const unsigned long emergencyHold = 5000;

// ===== Circular Buffer =====
struct Circular {
  static const int N = 8;
  int buf[N];
  int head, sz;
  Circular() : head(0), sz(0) {}
  void push(int v) {
    buf[(head + sz) % N] = v;
    if (sz < N) sz++;
    else         head = (head + 1) % N;
  }
  float avg() const {
    if (sz == 0) return 0;
    long sum = 0;
    for (int i = 0; i < sz; i++) sum += buf[(head + i) % N];
    return (float)sum / sz;
  }
};
Circular occ[2];
int qEst[2] = {0, 0};

// ===== Max-Heap for Emergency =====
struct Emergency {
  int priority;
  Lane lane;
};

struct MaxHeap {
  static const int CAP = 10;
  Emergency a[CAP];
  int n;
  MaxHeap() : n(0) {}
  bool empty() const { return n == 0; }
  void push(const Emergency &e) {
    if (n >= CAP) return;
    a[n] = e;
    int i = n++;
    while (i > 0) {
      int p = (i - 1) / 2;
      if (a[p].priority >= a[i].priority) break;
      Emergency t = a[p]; a[p] = a[i]; a[i] = t; i = p;
    }
  }
  Emergency pop() {
    Emergency top = a[0];
    a[0] = a[--n];
    int i = 0;
    while (true) {
      int l = 2*i + 1, r = 2*i + 2, m = i;
      if (l < n && a[l].priority > a[m].priority) m = l;
      if (r < n && a[r].priority > a[m].priority) m = r;
      if (m == i) break;
      Emergency t = a[m]; a[m] = a[i]; a[i] = t; i = m;
    }
    return top;
  }
};
MaxHeap heap;

// ===== Function Prototypes (important for Arduino IDE) =====
void setLights(State s);
long readDistanceCM(uint8_t trigPin, uint8_t echoPin);
int getLaneOccupancy(Lane lane);
void updateQueues();
unsigned long getGreenTargetMs(Lane lane);
void handleEmergency();
void normalCycle();
void checkEmergencyButton();

// ===== Global State =====
State st               = NS_GREEN;
bool  emergencyActive  = false;
unsigned long emergencyStart = 0;
Lane  emergencyLane    = LANE_NS;

// ===== Utility Functions =====
void setLights(State s) {
  digitalWrite(NS_R, LOW); digitalWrite(NS_Y, LOW); digitalWrite(NS_G, LOW);
  digitalWrite(EW_R, LOW); digitalWrite(EW_Y, LOW); digitalWrite(EW_G, LOW);
  switch (s) {
    case NS_GREEN:  digitalWrite(NS_G, HIGH); digitalWrite(EW_R, HIGH); break;
    case NS_YELLOW: digitalWrite(NS_Y, HIGH); digitalWrite(EW_R, HIGH); break;
    case EW_GREEN:  digitalWrite(EW_G, HIGH); digitalWrite(NS_R, HIGH); break;
    case EW_YELLOW: digitalWrite(EW_Y, HIGH); digitalWrite(NS_R, HIGH); break;
  }
}

long readDistanceCM(uint8_t trigPin, uint8_t echoPin) {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  long dur = pulseIn(echoPin, HIGH, 30000);
  return dur * 0.034 / 2;
}

int getLaneOccupancy(Lane lane) {
  long d = (lane == LANE_NS)
           ? readDistanceCM(NS_TRIG, NS_ECHO)
           : readDistanceCM(EW_TRIG, EW_ECHO);
  return (d > 0 && d < 15) ? 1 : 0;
}

void updateQueues() {
  for (int idx = 0; idx < 2; idx++) {
    int occNow = getLaneOccupancy((Lane)idx);
    occ[idx].push(occNow);
    qEst[idx] = (int)(occ[idx].avg() + 0.5);
  }
}

unsigned long getGreenTargetMs(Lane lane) {
  long t = baseGreen[lane] + (long)(adaptScale * qEst[lane]);
  if (t < (long)minGreen) t = minGreen;
  if (t > (long)maxGreen) t = maxGreen;
  return (unsigned long)t;
}

void handleEmergency() {
  if (!emergencyActive && !heap.empty()) {
    Emergency req = heap.pop();
    emergencyLane   = req.lane;
    emergencyActive = true;
    emergencyStart  = nowMs;
    st = (emergencyLane == LANE_NS) ? NS_GREEN : EW_GREEN;
    setLights(st);
    Serial.print("EMERGENCY START lane=");
    Serial.println((emergencyLane==LANE_NS)?"NS":"EW");
    tone(BUZZER, 1000, 200);
  }
  if (emergencyActive && nowMs - emergencyStart >= emergencyHold) {
    emergencyActive = false;
    Serial.println("EMERGENCY END");
    st = (emergencyLane == LANE_NS) ? EW_YELLOW : NS_YELLOW;
    stateStart = nowMs;
    setLights(st);
  }
}

void normalCycle() {
  switch (st) {
    case NS_GREEN:
      if (nowMs - stateStart >= getGreenTargetMs(LANE_NS)) {
        st = NS_YELLOW; stateStart = nowMs; setLights(st);
      }
      break;
    case NS_YELLOW:
      if (nowMs - stateStart >= yellowDur) {
        st = EW_GREEN; stateStart = nowMs; setLights(st);
      }
      break;
    case EW_GREEN:
      if (nowMs - stateStart >= getGreenTargetMs(LANE_EW)) {
        st = EW_YELLOW; stateStart = nowMs; setLights(st);
      }
      break;
    case EW_YELLOW:
      if (nowMs - stateStart >= yellowDur) {
        st = NS_GREEN; stateStart = nowMs; setLights(st);
      }
      break;
  }
}

void checkEmergencyButton() {
  static unsigned long pressStart = 0;
  static bool pressed = false;

  int v = digitalRead(BTN_EMER);
  if (v == HIGH && !pressed) {
    pressed = true;
    pressStart = nowMs;
  }
  if (v == LOW && pressed) {
    pressed = false;
    unsigned long dur = nowMs - pressStart;

    Emergency req;
    req.priority = (dur > 1500) ? 2 : 1;
    req.lane     = (dur > 1500) ? LANE_NS : LANE_EW;
    heap.push(req);

    Serial.print("EMER REQ pr=");
    Serial.print(req.priority);
    Serial.print(" lane=");
    Serial.println( (req.lane == LANE_NS) ? "NS" : "EW" );
  }
}

void setup() {
  Serial.begin(9600);

  // LEDs
  pinMode(NS_R, OUTPUT); pinMode(NS_Y, OUTPUT); pinMode(NS_G, OUTPUT);
  pinMode(EW_R, OUTPUT); pinMode(EW_Y, OUTPUT); pinMode(EW_G, OUTPUT);

  // Button & buzzer
  pinMode(BTN_EMER, INPUT);
  pinMode(BUZZER, OUTPUT);

  // Ultrasonic sensors
  pinMode(NS_TRIG, OUTPUT); pinMode(NS_ECHO, INPUT);
  pinMode(EW_TRIG, OUTPUT); pinMode(EW_ECHO, INPUT);

  // Initialize state machine
  st = NS_GREEN;
  stateStart = millis();
  setLights(st);

  Serial.println("System ready");
}

void loop() {
  nowMs = millis();
  updateQueues();
  checkEmergencyButton();

  if (emergencyActive || !heap.empty()) {
    handleEmergency();
  } else {
    normalCycle();
  }
}
